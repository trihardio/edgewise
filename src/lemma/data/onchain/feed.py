"""The Insider screen's live feeds, run inside the API while someone watches.

`touch()` (every GET /api/onchain) starts them; they stop `watch_minutes` after the last one, because the Bitcoin
mempool stream alone is about 1 GB a day. Big moves are appended to data/onchain/moves/YYYY-MM-DD.jsonl, so the
tables survive a restart and the insider bot's tools can read the last day. Every source is public and free:
  btc_mempool  blockchain.com socket, every new transaction       -> btc.parse (>= btc_min BTC moved)
  btc_blocks   mempool.space socket, new blocks (+ REST txids)     -> observed rows become confirmed
  eth          public Ethereum nodes, once a minute                -> eth.scan (>= usd_min)
  hyperliquid  leaderboard + positions of the top traders, 5 min   -> hyperliquid.summarize / changes
  binance      top-trader and crowd ratios, 5 min                   -> crowd.crowd
  stables      DefiLlama stablecoin supply, 15 min                  -> crowd.stablecoins
Third-party data is untrusted: sizes are capped, ids and addresses are checked against their formats before they are
kept, and the screen shows them as text.
"""
from __future__ import annotations

import json
import threading
import time
import urllib.request
from collections import deque
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from lemma.data.onchain import btc, crowd, eth, hyperliquid, labels

MOVES = labels.DIR / "moves"
BTC_WS = "wss://ws.blockchain.info/inv"
BLOCKS_WS = "wss://mempool.space/api/v1/ws"
SOURCES = {  # id: (what, from where)
    "btc_mempool": ("Bitcoin mempool", "blockchain.com socket"),
    "btc_blocks": ("Bitcoin blocks", "mempool.space socket"),
    "eth": ("Ethereum and stablecoins", "public Ethereum node"),
    "hyperliquid": ("Hyperliquid top traders", "Hyperliquid API"),
    "binance": ("Binance positioning", "Binance futures"),
    "stables": ("Stablecoin supply", "DefiLlama"),
}
DESKS = [  # the neural core's left side, in the insider bot's words
    ("whale", "Whale tracker"), ("exchange", "Exchange flows"), ("stables", "Stablecoins"),
    ("smart", "Smart money"), ("risk", "Risk flags"),
]


class Feed:
    def __init__(self, root: Path = MOVES) -> None:
        self.cfg = labels.config()
        self.root = root
        self.lock = threading.Lock()
        self.seen = 0.0
        self.gen = 0  # each start of the feeds; a loop from an older start stops itself
        self.loaded = False
        self.rows: deque[dict[str, Any]] = deque(maxlen=4000)   # BTC and ETH big moves, newest last
        self.smart_events: deque[dict[str, Any]] = deque(maxlen=1000)
        self.src = {k: {"id": k, "name": n, "via": v, "status": "idle", "last": None, "note": None, "count": 0} for k, (n, v) in SOURCES.items()}
        self.price: dict[str, float] = {}
        self.blocks: deque[dict[str, Any]] = deque(maxlen=12)
        self.smart: dict[str, Any] | None = None
        self.snap: dict[str, Any] | None = None
        self.crowd: list[dict[str, Any]] | None = None
        self.stables: dict[str, Any] | None = None
        self.eth_last: int | None = None

    # ── lifecycle ──
    def watching(self) -> bool:
        return time.time() - self.seen < float(self.cfg["watch_minutes"]) * 60

    def alive(self, gen: int) -> bool:
        return gen == self.gen and self.watching()

    def touch(self) -> None:
        with self.lock:
            was = self.watching()
            self.seen = time.time()
            if was:
                return
            self.gen += 1
            gen = self.gen
        self.load()
        for target in (self._btc_loop, self._blocks_loop, self._poll_loop):
            threading.Thread(target=target, args=(gen,), name=f"onchain-{target.__name__}", daemon=True).start()

    def mark(self, k: str, status: str, note: str | None = None, count: int = 0) -> None:
        with self.lock:
            s = self.src[k]
            s["status"], s["note"] = status, note
            if status == "live":
                s["last"] = time.time()
                s["count"] += count

    # ── storage ──
    def _file(self, t: float) -> Path:
        return self.root / f"{datetime.fromtimestamp(t, UTC):%Y-%m-%d}.jsonl"

    def append(self, items: list[dict[str, Any]]) -> None:
        if not items:
            return
        self.root.mkdir(parents=True, exist_ok=True)
        with self.lock, self._file(time.time()).open("a", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, separators=(",", ":")) + "\n")

    def load(self) -> None:
        """The last `keep_hours` of moves, once: the tables after a restart."""
        with self.lock:
            if self.loaded:
                return
            self.loaded = True
        rows, events = read_moves(self.root, time.time() - float(self.cfg["keep_hours"]) * 3600)
        with self.lock:
            self.rows.extend(rows)
            self.smart_events.extend(events)

    # ── Bitcoin ──
    def _btc_loop(self, gen: int) -> None:
        from websockets.sync.client import connect

        wait = 5.0
        while self.alive(gen):
            try:
                self.mark("btc_mempool", "connecting")
                with connect(BTC_WS, max_size=8 * 2**20, open_timeout=15, user_agent_header="Lemma") as ws:
                    ws.send(json.dumps({"op": "unconfirmed_sub"}))
                    wait = 5.0
                    while self.alive(gen):
                        msg = json.loads(ws.recv(timeout=60))
                        if msg.get("op") != "utx" or not isinstance(msg.get("x"), dict):
                            continue
                        row = btc.parse(msg["x"], labels.book(), self.price.get("BTC"), float(self.cfg["btc_min"]))
                        self.mark("btc_mempool", "live", count=1)
                        if row:
                            with self.lock:
                                known = any(r["id"] == row["id"] for r in self.rows)
                                if not known:
                                    self.rows.append(row)
                            if not known:
                                self.append([row])
            except Exception as e:  # noqa: BLE001 - reconnect with back-off
                self.mark("btc_mempool", "down", f"{type(e).__name__}: {str(e)[:120]}")
                time.sleep(wait)
                wait = min(wait * 2, 120)
        if gen == self.gen:
            self.mark("btc_mempool", "idle")

    def confirm(self, height: int, txids: set[str]) -> int:
        done = []
        with self.lock:
            for r in self.rows:
                if r["chain"] == "btc" and r["status"] == "observed" and r["id"] in txids:
                    r["status"], r["block"] = "confirmed", height
                    done.append({"id": r["id"], "confirmed": height})
        self.append(done)
        return len(done)

    def _blocks_loop(self, gen: int) -> None:
        from websockets.sync.client import connect

        wait = 5.0
        while self.alive(gen):
            try:
                self.mark("btc_blocks", "connecting")
                with connect(BLOCKS_WS, max_size=16 * 2**20, open_timeout=15, user_agent_header="Lemma") as ws:
                    ws.send(json.dumps({"action": "want", "data": ["blocks"]}))
                    wait = 5.0
                    while self.alive(gen):
                        try:
                            msg = json.loads(ws.recv(timeout=30))
                        except TimeoutError:
                            continue  # a quiet socket: a block comes every 10 minutes on average
                        new = msg.get("blocks") or ([msg["block"]] if isinstance(msg.get("block"), dict) else [])
                        for b in new:
                            self._block(b, fetch="block" in msg)
                        if new:
                            self.mark("btc_blocks", "live", count=len(new))
            except Exception as e:  # noqa: BLE001
                self.mark("btc_blocks", "down", f"{type(e).__name__}: {str(e)[:120]}")
                time.sleep(wait)
                wait = min(wait * 2, 120)
        if gen == self.gen:
            self.mark("btc_blocks", "idle")

    def _block(self, b: dict[str, Any], fetch: bool) -> None:
        bid, height = str(b.get("id") or ""), int(b.get("height") or 0)
        if not btc.TXID_RE.match(bid):
            return
        pool = ((b.get("extras") or {}).get("pool") or {}).get("name")
        with self.lock:
            if any(x["height"] == height for x in self.blocks):
                return
            self.blocks.append({"height": height, "id": bid, "time": b.get("timestamp"), "txs": b.get("tx_count"), "pool": pool})
        if fetch:  # the first message lists recent blocks; only a new one is checked against the observed rows
            try:
                req = urllib.request.Request(f"https://mempool.space/api/block/{bid}/txids", headers={"User-Agent": "Lemma"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    txids = {t for t in json.loads(r.read(8 * 2**20)) if isinstance(t, str)}
                self.confirm(height, txids)
            except Exception as e:  # noqa: BLE001 - its rows stay observed; the socket keeps going
                self.mark("btc_blocks", "live", f"block {height:,}: txids not read ({type(e).__name__})")

    # ── polled sources ──
    def _poll_loop(self, gen: int) -> None:
        rpc = eth.Rpc(list(self.cfg["eth_rpc"]))
        hl = self.cfg["hyperliquid"]
        due = {"price": 0.0, "eth": 0.0, "hyperliquid": 0.0, "binance": 0.0, "stables": 0.0, "save": time.time() + 300}
        every = {"price": 60, "eth": 60, "hyperliquid": float(hl["refresh_s"]), "binance": 300, "stables": 900, "save": 300}
        while self.alive(gen):
            now = time.time()
            for job in [k for k, t in due.items() if t <= now]:
                due[job] = now + every[job]
                try:
                    self._job(job, rpc, hl, now)
                except Exception as e:  # noqa: BLE001 - shown on the source's tile; the next round tries again
                    if job in self.src:
                        self.mark(job, "down", f"{type(e).__name__}: {str(e)[:120]}")
                    elif job == "price":
                        self.mark("eth", "down", f"prices: {type(e).__name__}: {str(e)[:100]}")
            time.sleep(2)
        labels.book().save()
        if gen == self.gen:
            for k in ("eth", "hyperliquid", "binance", "stables"):
                self.mark(k, "idle")

    def _job(self, job: str, rpc: eth.Rpc, hl: dict[str, Any], now: float) -> None:
        if job == "price":
            self.price.update(crowd.prices(("BTC", "ETH")))
        elif job == "eth":
            rows, self.eth_last = eth.scan(rpc, self.eth_last, labels.book(), self.price.get("ETH"), float(self.cfg["usd_min"]),
                                           int(self.cfg["eth_max_blocks"]), now)
            with self.lock:
                known = {key(r) for r in self.rows}
                rows = [r for r in rows if key(r) not in known]
                self.rows.extend(rows)
            self.append(rows)
            self.mark("eth", "live", f"block {self.eth_last:,}", count=len(rows))
        elif job == "hyperliquid":
            traders = hyperliquid.leaders(int(hl["top"]), float(hl["min_account"]), float(hl["leaders_hours"]))
            snap = hyperliquid.snapshot(traders)
            events = hyperliquid.changes(self.snap, snap, float(hl["min_change_usd"]))
            with self.lock:
                self.snap, self.smart = snap, hyperliquid.summarize(snap)
                self.smart_events.extend(events)
            self.append(events)
            self.mark("hyperliquid", "live", f"{len(snap['traders'])} traders", count=len(events))
        elif job == "binance":
            self.crowd = crowd.crowd(list(self.cfg["crowd"]))
            self.mark("binance", "live", count=len(self.crowd))
        elif job == "stables":
            self.stables = crowd.stablecoins()
            self.mark("stables", "live", count=1)
        elif job == "save":
            labels.book().save()

    # ── what the screen gets ──
    def state(self, limit: int = 120) -> dict[str, Any]:
        self.load()
        cut = time.time() - float(self.cfg["keep_hours"]) * 3600
        with self.lock:
            rows = [r for r in self.rows if r["seen"] >= cut]
            events = [e for e in self.smart_events if e["seen"] >= cut]
            src = [dict(s) for s in self.src.values()]
            blocks = list(self.blocks)[::-1]
        times = repeats(rows)
        btc_rows = [tag(r, times) for r in sorted((r for r in rows if r["chain"] == "btc"), key=lambda r: -r["seen"])[:limit]]
        eth_rows = [tag(r, times) for r in sorted((r for r in rows if r["chain"] == "eth"), key=lambda r: -r["seen"])[:limit]]
        counts = {c: sum(r["chain"] == c for r in rows) for c in ("btc", "eth")}
        return {
            "watching": self.watching(), "now": time.time(), "sources": src, "blocks": blocks, "price": self.price,
            "btc": btc_rows, "eth": eth_rows, "counts": counts,
            "flows": flows(rows), "smart": self.smart, "smart_events": sorted(events, key=lambda e: -e["seen"])[:limit],
            "crowd": self.crowd, "stables": self.stables, "core": core(rows, events),
            "labels": labels.book().stats(),
            "config": {k: self.cfg[k] for k in ("btc_min", "usd_min", "watch_minutes", "keep_hours")},
        }


def key(r: dict[str, Any]) -> str:
    """One row per transaction, or per transfer log inside one (a stablecoin transaction can move several times)."""
    return f"{r['id']}:{r.get('log')}:{r['asset']}"


def repeats(rows: list[dict[str, Any]]) -> dict[str, int]:
    """How often each wallet shows up in the day's big moves: a wallet that keeps moving size is worth a look even
    with no label (an exchange, custodian or fund cold wallet, most often)."""
    n: dict[str, int] = {}
    for r in rows:
        for a in {r["from"]["addr"], r["to"]["addr"]} - {None}:
            n[a] = n.get(a, 0) + 1
    return n


def tag(r: dict[str, Any], times: dict[str, int]) -> dict[str, Any]:
    return {**r, "from": {**r["from"], "times": times.get(r["from"]["addr"], 0)}, "to": {**r["to"], "times": times.get(r["to"]["addr"], 0)}}


def read_moves(root: Path, since: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Big moves (BTC, ETH, stablecoins) and Hyperliquid events recorded since `since`, confirmations applied."""
    rows: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    conf: dict[str, int] = {}
    day, last = datetime.fromtimestamp(since, UTC).date(), datetime.now(UTC).date()
    while day <= last:
        p = root / f"{day:%Y-%m-%d}.jsonl"
        day += timedelta(days=1)
        if not p.is_file():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                it = json.loads(line)
            except ValueError:
                continue
            if "confirmed" in it:
                conf[str(it["id"])] = int(it["confirmed"])
            elif float(it.get("seen") or 0) >= since:
                (events if it.get("chain") == "hl" else rows).append(it)
    for r in rows:
        eth.unlabel_zero(r)
        if r["id"] in conf:
            r["status"], r["block"] = "confirmed", conf[r["id"]]
    return rows, events


def flows(rows: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Moves into and out of labelled exchanges by asset, and how much of the moved amount carried any label."""
    out: dict[str, dict[str, float]] = {}
    for r in rows:
        f = out.setdefault(r["asset"], {"in": 0.0, "out": 0.0, "net": 0.0, "moved": 0.0, "labelled": 0.0, "n": 0})
        f["in"] += r["ex_in"]
        f["out"] += r["ex_out"]
        f["moved"] += r["amount"]
        f["n"] += 1
        if r["from"]["owner"] or r["to"]["owner"]:
            f["labelled"] += r["amount"]
    for f in out.values():
        f["net"] = f["in"] - f["out"]
    return out


def core(rows: list[dict[str, Any]], events: list[dict[str, Any]], assets: int = 8) -> dict[str, Any]:
    """The neural core: desks on the left, assets on the right, one string per event seen (not AI runs)."""
    links: dict[tuple[str, str], int] = {}

    def add(desk: str, asset: str) -> None:
        links[(desk, asset)] = links.get((desk, asset), 0) + 1

    for r in rows:
        add("stables" if r["asset"] in ("USDT", "USDC") else "whale", r["asset"])
        if r["flow"] and r["flow"] != "internal":
            add("exchange", r["asset"])
        if r["risk"]:
            add("risk", r["asset"])
    for e in events:
        add("smart", e["asset"])
    totals: dict[str, int] = {}
    for (_, a), n in links.items():
        totals[a] = totals.get(a, 0) + n
    keep = sorted(totals, key=lambda a: -totals[a])[:assets]
    return {"desks": [{"id": d, "name": n, "events": sum(c for (k, _), c in links.items() if k == d)} for d, n in DESKS],
            "assets": [{"id": a, "events": totals[a]} for a in keep],
            "links": [{"desk": d, "asset": a, "n": n} for (d, a), n in links.items() if a in keep]}


_feed: Feed | None = None
_feed_lock = threading.Lock()


def feed() -> Feed:
    global _feed
    with _feed_lock:
        if _feed is None:
            _feed = Feed()
        return _feed

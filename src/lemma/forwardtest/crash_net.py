"""Crash Net on paper: resting buy orders far under the most traded coins, filled only inside a liquidation cascade (round 20).

The rule is the reviewer's rebuild, `scripts/research/round20/review_statarb/` (c1 to c3), copied and not changed
(tests/test_crash_net.py plays its trades again on the same bars):
- Coins: the 20 most traded Binance USDT perps by 14-day median daily volume, $2m or more, 30+ days old, no memecoins.
  v = the coin's hourly volatility over the last 720 hours. Both are fixed once a UTC day.
- For every 15-minute bar one buy per coin and depth (5, 7, 10 and 14 v under the price), good for that bar only.
- Out: a resting sell that takes back 80% of the drop, or at market one hour after the bar that filled it. From January 2027 also:
  where fewer than 6 coins fill in the same bar it is no cascade, and they are sold at market when the next bar begins.
- Each order is 1/80 of the account, so all of them together are 1x. Never more: the review marked this book down 48% inside
  one bar on 10 October 2025, and leverage of 2 would have made that a wiped-out account.
- Costs as tested: 0.02% on a resting order, 0.05% plus slippage at market, real funding.

Honest fills: the order for a bar is priced from the open of the bar BEFORE it and written to the ledger while that bar still
runs (the review's "one bar late" test: 19.9% a year against 18.6%). It fills when the bar trades 0.1% through it, at its price
or the bar's lower open. A bar whose orders were not written in time is only counted in `missed`. The sell price is
written with the buy, so in the 2% of fills where the bar opened under the buy it is a little higher than the tested one.
The bar at 00:00 UTC is still priced with the coins of the day before: the new list needs that day to be over.
shortcut: Bybit-only coins are left out of the ranks; add Bybit's volumes if one ever belongs in the top 20.
Its own 100,000 USDT account in `crash_net.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from functools import lru_cache
from statistics import median
from types import ModuleType
from typing import Any

import numpy as np

from lemma.data import binance_budget
from lemma.data.crypto_universe import not_a_coin
from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import flow_book as fb
from lemma.screener.crypto import Binance

log = logging.getLogger(__name__)
RULE, FILE = "crypto-crash-net", "crash_net.json"
CONFIG = json.loads((bot.ROOT / "config/round20/crash_net.json").read_text(encoding="utf-8"))
MEMES, MEME_NAMES, NOT_MEMES = (set(CONFIG[k]) for k in ("memes", "meme_names", "not_memes"))
BAR, HOUR, DAY = 900, 3_600, 86_400
MIN_QV, MIN_AGE = 2e6, 30
THROUGH, BACK = 0.001, 0.8           # a fill needs a trade this far past the price; share of the drop the sell takes back
REST, TAKER = 2e-4, 5e-4
SETTLE = 20          # seconds into a bar: the closed bar is final and the funding of that moment is posted
RETRY = 60
HALT = 60.0          # percent under the peak: 1.25 x the 48% the review marked inside 10 October 2025, because the 5.7% of its midnight marks
                     # hides it (this module replayed on that day: 51% down at the lows, up 0.5% at the end); frozen 2026-12-23
TESTED = {"sharpe": 1.77, "year_pct": 18.6, "max_drawdown_pct": 5.7, "worst_inside_day_pct": 48.0, "window": "2021-01 to 2026-11"}
# Bars are counted in 15 minutes since 1970. seen: last bar judged. orders: the buys of the running bar and of the coming one
BLANK: dict[str, Any] = fb.BLANK | {"balance": fb.EQUITY0, "seen": None, "list": {"day": 0, "v": {}}, "orders": [], "lots": [],
                                    "trades": [], "missed": [], "worst_pct": 0.0, "funding": 0.0, "cost": 0.0}


# ── public data ──
def get(path: str, **params: Any) -> Any:
    """Binance futures, inside the shared request budget."""
    url = f"{Binance.base}/fapi/v1/{path}?{urllib.parse.urlencode(params)}"
    try:
        with binance_budget.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-research-reader"}), timeout=15) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 400 and "symbol" in params:  # the contract no longer exists: it has no bars, which is an answer
            return []
        raise


def klines(sym: str, interval: str, start: float, limit: int) -> list[list[Any]]:
    return get("klines", symbol=sym, interval=interval, startTime=int(start * 1000), limit=limit)


def every(fn: Callable[[str], Any], syms: list[str], what: str) -> dict[str, Any]:
    """fn(coin) for all coins, or an error: a guess for the one that failed could hide a fill."""
    got = fb._many(fn, syms)
    got |= fb._many(fn, [s for s in syms if s not in got])  # among 500 requests one dropped connection is common
    if len(got) < len(syms):
        raise RuntimeError(f"{what}: {len(got)} of {len(syms)} coins answered")
    return got


def read(bars: dict[str, dict[int, tuple[float, ...]]], syms: list[str], b: int, n: int) -> None:
    """Add the last `n` bars of the coins not read yet, the running bar `b` included: {coin: {bar: (open, high, low, close)}}."""
    want = [s for s in syms if s not in bars]
    got = every(lambda s: {int(r[0]) // (BAR * 1000): tuple(map(float, r[1:5])) for r in klines(s, "15m", (b - n + 1) * BAR, n)},
                want, "15-minute bars")
    late = [s for s, rows in got.items() if rows and b - 4 < max(rows) < b]  # older than that: the contract has stopped trading
    if late or sum(b in rows for rows in got.values()) < 0.9 * len(want):
        raise RuntimeError(f"the last 15-minute bars have not arrived ({', '.join(late[:5])})")
    bars.update(got)


def funding(syms: set[str], since: float) -> dict[str, list[tuple[int, float, float | None]]]:
    """{coin: [(second, rate, mark price)]} of every funding stamp after `since`."""
    return every(lambda s: [(round(r["fundingTime"] / 60_000) * 60, float(r["fundingRate"]), float(r.get("markPrice") or 0) or None)
                            for r in get("fundingRate", symbol=s, startTime=int(since * 1000), limit=1000)], sorted(syms), "funding")


# ── the rule ──
def pick(bar: int) -> dict[str, Any]:
    year = datetime.fromtimestamp(bar * BAR, UTC).year
    return CONFIG["picks"][str(max(int(y) for y in CONFIG["picks"] if int(y) <= year))]


def meme(sym: str) -> bool:
    return sym in MEMES or (sym not in NOT_MEMES and re.sub(r"^1(0{3,8}|M)", "", sym[:-4]) in MEME_NAMES)


def closed(s: str, interval: str, start: float, step: int, n: int, col: int) -> list[float]:
    """One column of a coin's last `n` bars before `start`; empty when the last of them is missing."""
    with binance_budget.bulk():  # waits for room: other books read at the same minute
        rows = klines(s, interval, start - n * step, n)
    return [float(r[col]) for r in rows] if rows and rows[-1][0] == (start - step) * 1000 else []


@lru_cache(maxsize=1)
def volumes(day: int) -> dict[str, float]:
    """{coin: median daily volume of the 14 days before UTC day `day`}. Kept for the day: crash_net_all.py asks for the same 500 coins."""
    start = day * DAY
    live = {s["symbol"]: s["onboardDate"] / 1000 for s in get("exchangeInfo")["symbols"]
            if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING"
            and s.get("underlyingType", "COIN") == "COIN"}
    bases = {s[:-4] for s in live}
    names = [s for s, t in live.items() if start - t >= MIN_AGE * DAY and not meme(s) and not not_a_coin(s[:-4], bases)]

    if len(names) < 100:
        raise RuntimeError(f"Binance listed only {len(names)} coins")
    return {s: median(q) for s, q in every(lambda s: closed(s, "1d", start, DAY, 14, 7), names, "daily volumes").items() if len(q) == 14}


def choose(day: int, top: int | None = None, least: int | None = None) -> dict[str, float]:
    """{coin: hourly volatility} of UTC day `day`, from bars closed before it: the `top` most traded coins, most traded first."""
    top, med = top or pick(day * DAY // BAR)["top"], volumes(day)
    ranked = sorted((s for s in med if med[s] >= MIN_QV), key=lambda s: -med[s])[:top + 5]  # five spare: one may lack hours
    got = every(lambda s: closed(s, "1h", day * DAY, HOUR, 721, 4), ranked, "hourly closes")
    v = {s: float(np.diff(np.log(got[s])).std(ddof=1)) for s in ranked if len(got[s]) > 700}
    if len(v) < (least or top):
        raise RuntimeError(f"daily list: only {len(v)} coins")
    return dict(list(v.items())[:top])


def nets(L: dict[str, Any], bars: dict[str, dict[int, tuple[float, ...]]], x: int, depths: list[int] | None = None) -> list[dict[str, Any]]:
    """The buys for bar `x`, priced from the open of the bar before it."""
    out = []
    for s, v in L["list"]["v"].items():
        for m in depths or pick(x)["depths"] if x - 1 in bars.get(s, {}) else ():
            if m * v < 1:
                ref = bars[s][x - 1][0]
                limit = ref * (1 - m * v)
                out.append({"sym": s, "m": m, "ref": ref, "limit": limit, "target": limit + BACK * (ref - limit)})
    return out


def split(o: dict[str, Any], lots: list[dict[str, Any]], x: int) -> list[dict[str, Any]]:
    """The lots a filled buy becomes: `units` of the bar's order size, held for `hold` bars. None while this coin and depth is held."""
    if any((p["sym"], p["m"]) == (o["sym"], o["m"]) for p in lots):
        return []
    return [{"units": 1.0, "hold": pick(x)["hours"] * HOUR // BAR}]


# ── the account ──
def value(L: dict[str, Any], price: Callable[[dict[str, Any]], float]) -> float:
    return L["balance"] + sum(p["qty"] * (price(p) - p["fill"]) for p in L["lots"])


def close(L: dict[str, Any], p: dict[str, Any], price: float, until: float, why: str) -> dict[str, Any]:
    fee = REST if why == "target" else TAKER + (2e-4 if p["sym"] in ("BTCUSDT", "ETHUSDT") else 1e-3)
    cost = p["qty"] * price * fee
    L["lots"].remove(p)
    L["balance"] += p["qty"] * (price - p["fill"]) - cost
    L["cost"] += cost
    return p | {"exit": price, "until": until, "why": why, "cost": p["cost"] + cost}


def judge(L: dict[str, Any], bars: dict[str, dict[int, tuple[float, ...]]], x: int, ghosts: dict[Any, int],
          m: ModuleType) -> list[dict[str, Any]]:
    """Play the closed bar `x`: the resting sells, then the buys that were written before it began."""
    rows = {s: r[x] for s, r in bars.items() if x in r}
    held, gone = list(L["lots"]), []  # a sell inside this bar frees its place at the next one
    for p in list(L["lots"]):
        if p["sym"] in rows and rows[p["sym"]][1] >= p["target"] * (1 + THROUGH):
            gone.append(close(L, p, p["target"], x * BAR, "target"))
    logged, missed = next((o for o in L["orders"] if o["bar"] == x), None), 0
    free = L["balance"] - sum(p["qty"] * p["fill"] for p in L["lots"])  # never above 1x
    for o in logged["rows"] if logged else m.nets(L, bars, x):
        s, key = o["sym"], (o["sym"], o["m"])
        if s not in rows or rows[s][2] > o["limit"] * (1 - THROUGH) or not (parts := m.split(o, held, x)):
            continue
        if not logged:  # never filled afterwards
            if ghosts.get(key, 0) <= x:
                ghosts[key], missed = x + parts[0]["hold"], missed + 1
            continue
        fill = min(o["limit"], rows[s][0])
        for part in parts:
            size = min(logged["size"] * part.pop("units"), free)
            if size <= 1:
                continue
            cost = size * REST
            free -= size + cost
            L["balance"] -= cost
            L["cost"] += cost
            L["lots"].append({"sym": s, "m": o["m"], "bar": x, "logged": logged["logged"], "ref": o["ref"], "fill": fill, "size": size,
                              "qty": size / fill, "cost": cost, "price": fill, "due": x + part.pop("hold"), "target": o["target"], **part})
    new = [p for p in L["lots"] if p["bar"] == x]
    if len({p["sym"] for p in new}) < m.pick(x)["min_coins"]:  # one coin falling alone is not a cascade: out at the next look
        for p in new:
            p["due"] = x + 1
    if missed:
        L["missed"].append({"t": x * BAR, "orders": missed})
        log.warning("crash net: %d orders were not written before their bar and count as missed", missed)
    low = value(L, lambda p: rows[p["sym"]][2] if p["sym"] in rows else p["price"])  # as the review marked it
    L["worst_pct"] = max(L["worst_pct"], round(100 * (1 - low / L["peak"]), 2))
    for p in L["lots"]:
        p["price"] = rows[p["sym"]][3] if p["sym"] in rows else p["price"]
    return gone


def book(L: dict[str, Any], gone: list[dict[str, Any]]) -> None:
    """Charge the funding of the closed lots and write their rows."""
    stamped = [p for p in gone if p["until"] // HOUR > p["bar"] * BAR // HOUR]  # funding only falls on whole hours
    paid = funding({p["sym"] for p in stamped}, min(p["bar"] for p in stamped) * BAR) if stamped else {}
    for p in gone:
        f = sum(p["qty"] * (mark or p["fill"]) * rate for t, rate, mark in paid.get(p["sym"], []) if p["bar"] * BAR < t <= p["until"])
        pnl = p["qty"] * (p["exit"] - p["fill"]) - p["cost"] - f
        L["balance"] -= f
        L["funding"] -= f
        L["coins"][p["sym"]] = L["coins"].get(p["sym"], 0.0) + pnl
        L["trades"].append({"symbol": f"BINANCE:{p['sym']}.P", "depth": p["m"], "logged": p["logged"], "opened": p["bar"] * BAR,
                            "closed": p["until"], "ref": p["ref"], "entry": p["fill"], "exit": p["exit"], "size": round(p["size"], 2),
                            "why": p["why"], "late_min": max(0.0, round((p["until"] - p["due"] * BAR) / 60, 1)),
                            "funding": round(-f, 4), "cost": round(p["cost"], 4), "pnl": round(pnl, 4),
                            "ret_pct": round(100 * pnl / p["size"], 4)})


def positions(lots: list[dict[str, Any]], equity: float) -> dict[str, dict[str, float]]:
    """The lots of each coin added up, in flow_book's shape. weekend_snapback.py uses it too."""
    out: dict[str, dict[str, float]] = {}
    for p in lots:
        q = out.setdefault(p["sym"], {"qty": 0.0, "price": p["price"]})
        q["qty"] += p["qty"]
        q["weight"] = round(q["qty"] * q["price"] / equity, 5)
    return out


def look(L: dict[str, Any], b: int, clock: Callable[[], float], bars: dict[str, Any], m: ModuleType) -> None:
    """Judge every bar closed since the last look, sell what is due at the price of this moment, mark, and check the stop rule."""
    if L["seen"] is None:
        L["seen"], L["since"] = b, clock()  # the bar the account opens in had no orders to miss
    syms = {*L["list"]["v"], *(r["sym"] for o in L["orders"] for r in o["rows"]), *(p["sym"] for p in L["lots"])}
    read(bars, sorted(syms), b, min(max(b - L["seen"], 1) + 2, 1500))
    now, gone, ghosts = clock(), [], {}
    for x in range(L["seen"] + 1, b):
        gone += judge(L, bars, x, ghosts, m)
    for p in L["lots"]:
        p["price"] = bars[p["sym"]][b][3] if b in bars[p["sym"]] else p["price"]  # a coin that is gone keeps its last price
    gone += [close(L, p, p["price"], now, "time") for p in list(L["lots"]) if p["due"] <= b]
    if value(L, lambda p: p["price"]) <= L["peak"] * (1 - m.HALT / 100):
        L["killed"], L["orders"] = now, []
        gone += [close(L, p, p["price"], now, "stop rule") for p in list(L["lots"])]
    book(L, gone)
    L["seen"], L["equity"] = max(L["seen"], b - 1), value(L, lambda p: p["price"])
    L["peak"], L["positions"] = max(L["peak"], L["equity"]), positions(L["lots"], L["equity"])
    cr.record(L, now)


def place(L: dict[str, Any], b: int, clock: Callable[[], float], bars: dict[str, Any], m: ModuleType) -> None:
    """Write the buys for the next bar while bar `b` still runs. On the first bar of a UTC day the coins are chosen again."""
    if L["killed"]:
        return
    day = b * BAR // DAY
    if L["list"]["day"] != day:
        L["list"] = {"day": day, "v": m.choose(day)}
    read(bars, list(L["list"]["v"]), b, 2)
    rule = m.pick(b + 1)
    rows, n = m.nets(L, bars, b + 1), rule["top"] * len(rule["depths"])
    if (at := clock()) >= (b + 1) * BAR - 2:
        raise RuntimeError("the next bar began before its orders were written")
    L["orders"] = [o for o in L["orders"] if o["bar"] == b] + [
        {"bar": b + 1, "logged": round(at, 1), "size": round(L["balance"] / n, 2), "rows": rows}]


def tick(now: float | None = None, m: ModuleType | None = None) -> None:
    """The bot loop's one guarded call: one look every 15 minutes, just after the bar closes.
    `m` is the account's module, with its FILE, HALT, pick, choose, nets and split: this one, or crash_net_all."""
    m = m or sys.modules[__name__]
    if not bot.settings()["running"]:
        return
    began = time.time()
    start = began if now is None else now
    b = int(start // BAR)
    if start % BAR < SETTLE:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(m.FILE, {})
        done = L["seen"] is not None and L["seen"] >= b - 1 and any(o["bar"] > b for o in L["orders"])
        if L["killed"] or start < L["next_try"] or done or bot.lid_closed():
            return
        bars: dict[str, Any] = {}
        for step in (look, place):  # a failed daily list must not hold up a sale
            new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
            try:
                step(new, b, lambda: start + time.time() - began, bars, m)
                new["error"], new["next_try"], L = None, 0.0, new
                bot._write(m.FILE, L)
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("crash net paper job failed")
                L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", start + RETRY
                bot._write(m.FILE, L)
                break


def status(m: ModuleType | None = None) -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the resting buys, the closed trades and the missed bars. No network."""
    m = m or sys.modules[__name__]
    L = copy.deepcopy(BLANK) | bot._read(m.FILE, {})
    return fb.status(m.FILE, m.RULE, m.TESTED) | {
        "tier": "WIN", "venue": "crypto", "halt_pct": m.HALT, "worst_inside_pct": L["worst_pct"],
        "orders": [{"symbol": f"BINANCE:{r['sym']}.P", "side": "buy", "price": r["limit"], "size": round(o["size"] * r.get("units", 1.0), 2),
                    "below_pct": round(100 * (1 - r["limit"] / r["ref"]), 2), "from": o["bar"] * BAR, "logged": o["logged"]}
                   for o in L["orders"][-1:] for r in o["rows"]],
        "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]), "missed": L["missed"][-20:][::-1]}

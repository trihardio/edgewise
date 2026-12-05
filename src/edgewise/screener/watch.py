"""Setup Watch: the Screener scan, rerun on its own, with new setups sent to the notification bell (Rassam, 2026-11-28:
"constantly search for coins that aligns with the strategies i built", "i can adjust what is being alerted").

A daemon thread in the API (started by api/app.py's lifespan, like brief/daily.py) ticks once a minute. For each watched
scan (market x kind; crypto covers Binance and Bybit) that is due, it starts the popup's own scan in its own process
(`scan.start`, so an API reload never kills a scan). When that job finishes, the rows that pass the alert filters and
were not in the previous finished scan of the same kind become notifications. "New" is a symbol + strategy + side that
was not listed last time, or that went from "setting up" to "fired".

Due:
- crypto: once per closed bar of the smallest timeframe among that kind's live strategies (60 s after the bar ends);
  never while that kind has no live strategy.
- idx / us swing: once a weekday after the daily close (IDX 16:45 Jakarta, US 16:30 New York).
- idx / us intraday: every 60 minutes while the session is open (IDX 10:00-16:30, US 10:30-16:30 local).
- a scan never run before is due at once, so the bell has something on the first start.

State lives on disk (data/cache/screener/watch/), so a restart picks up where it was. Two API processes (make api and
the Mac app) share it under a file lock; the one that does not get the lock skips that tick. No AI, free data, paper only.
"""

from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import logging
import os
import threading
import time
from collections.abc import Iterator
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from edgewise.core.jsonsafe import sanitize
from edgewise.screener import CACHE

log = logging.getLogger(__name__)
DIR = CACHE / "watch"
TICK = 60                  # seconds between checks
DELAY = 60                 # seconds after a crypto bar ends before it is scanned (the venue's candle is final by then)
MAX_FEED = 300             # notifications kept
MAX_RUNNING = 2            # watch scans at once (each is its own process), never two on one data source
STALE_JOB = 1800           # a job still "running" after this long is treated as stopped
RETRY, MAX_RETRIES = 600, 3  # a scan cut short by a request limit is run again 10 minutes later, at most 3 times

# key -> (market, kind, venue). The labels are what the bell's settings show.
SCANS: dict[str, tuple[str, str, str]] = {
    "idx:swing": ("idx", "swing", "binance"), "idx:intraday": ("idx", "intraday", "binance"),
    "crypto:swing": ("crypto", "swing", "all"), "crypto:intraday": ("crypto", "intraday", "all"),  # Binance + Bybit
    "us:swing": ("us", "swing", "binance"), "us:intraday": ("us", "intraday", "binance"),
}
GRADES = ("A", "B", "C", "D")
SIDES = ("long", "short")
DEFAULTS: dict[str, Any] = {
    "enabled": True,
    # IDX first (the IHSG focus), then coins; US is one click away in the bell's settings
    "scans": {k: not k.startswith("us:") for k in SCANS},
    "min_grade": "C",      # the row's trade grade (screener/tradegrade.py), A best
    "fired_only": True,    # False: also rows "setting up" (most conditions hold, the full entry not yet)
    "sides": ["long", "short"],
    "max_per_scan": 8,     # the best rows of one scan; more than this from one scan is noise, not news
}
SESSION = {  # local tz, intraday window (first and last hour a 1h bar can have closed), swing run time
    "idx": (ZoneInfo("Asia/Jakarta"), (10, 0), (16, 30), (16, 45)),
    "us": (ZoneInfo("America/New_York"), (10, 30), (16, 30), (16, 30)),
}

_started = False
_tf_cache: dict[str, tuple[float, int]] = {}


# ── settings ─────────────────────────────────────────────────
def _read(name: str, default: Any) -> Any:
    try:
        return json.loads((DIR / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _write(name: str, data: Any) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    tmp = DIR / f"{name}.tmp"
    tmp.write_text(json.dumps(sanitize(data), ensure_ascii=False), encoding="utf-8")
    tmp.replace(DIR / name)


def settings() -> dict[str, Any]:
    return clean_settings(_read("settings.json", {}))


def clean_settings(raw: dict[str, Any]) -> dict[str, Any]:
    """Merge saved or sent values over the defaults, keeping only known keys and values (a trust boundary: the route
    passes the request body through here)."""
    s = json.loads(json.dumps(DEFAULTS))
    raw = raw if isinstance(raw, dict) else {}
    if isinstance(raw.get("enabled"), bool):
        s["enabled"] = raw["enabled"]
    sent = raw["scans"] if isinstance(raw.get("scans"), dict) else {}
    for kind in ("swing", "intraday"):  # saved before 2026-11-29, one switch per venue: on if either was on
        old = [sent.get(f"crypto:{kind}:{v}") for v in ("binance", "bybit")]
        if any(isinstance(x, bool) for x in old):
            s["scans"][f"crypto:{kind}"] = True in old
    for k, v in (raw.get("scans") or {}).items() if isinstance(raw.get("scans"), dict) else ():
        if k in SCANS and isinstance(v, bool):
            s["scans"][k] = v
    if raw.get("min_grade") in GRADES:
        s["min_grade"] = raw["min_grade"]
    if isinstance(raw.get("fired_only"), bool):
        s["fired_only"] = raw["fired_only"]
    if isinstance(raw.get("sides"), list):
        s["sides"] = [x for x in SIDES if x in raw["sides"]]
    if isinstance(raw.get("max_per_scan"), int) and not isinstance(raw["max_per_scan"], bool):
        s["max_per_scan"] = max(1, min(30, raw["max_per_scan"]))
    return s


def save_settings(raw: dict[str, Any]) -> dict[str, Any]:
    s = clean_settings(raw)
    _write("settings.json", s)
    return s


# ── when a scan is due ───────────────────────────────────────
def _crypto_period(kind: str) -> int:
    """Seconds of the smallest bar among this kind's live crypto strategies (cached 30 minutes: reading the grades
    and specs takes a moment). 0 when none is live: that scan is watch only and can never alert, so it only runs when
    asked."""
    hit = _tf_cache.get(kind)
    if hit and time.time() - hit[0] < 1800:
        return hit[1]
    from edgewise.screener import scan
    try:
        tfs = [scan.TF_SECONDS.get(s["tf"], 3600) for s in scan.strategies("crypto", kind)]
    except Exception:  # noqa: BLE001 - grades unreadable for a moment: fall back to the kind's usual bar
        tfs = [3600 if kind == "intraday" else 86_400]
    period = max(900, min(tfs)) if tfs else 0
    _tf_cache[kind] = (time.time(), period)
    return period


def due(market: str, kind: str, last: float | None, now: float, period: int | None = None) -> bool:
    """Whether a scan of this market and kind should start now, given when the last one started."""
    p = (_crypto_period(kind) if period is None else period) if market == "crypto" else None
    if p == 0:
        return False
    if last is None:
        return True
    if p:
        mark = now - (now % p) + DELAY  # this bar's scan time
        if now < mark:
            mark -= p
        return last < mark <= now
    tz, (oh, om), (ch, cm), (sh, sm) = SESSION[market]
    loc = datetime.fromtimestamp(now, tz)
    if loc.weekday() >= 5:
        return False
    if kind == "swing":
        mark = loc.replace(hour=sh, minute=sm, second=0, microsecond=0)
        return loc >= mark and last < mark.timestamp()
    if not ((oh, om) <= (loc.hour, loc.minute) <= (ch, cm)):
        return False
    return now - last >= 3600 - TICK  # hourly while the session is open


def source(key: str) -> str:
    """The data source a scan leans on: the crypto exchanges, or Yahoo for IDX and US stocks."""
    return "crypto" if SCANS[key][0] == "crypto" else "yahoo"


def partial(res: dict[str, Any]) -> bool:
    """The scan says a source limited it (scan.py writes '... the scan is partial' on HTTP 429)."""
    return any("partial" in str(e) or "429" in str(e) for e in res.get("errors") or [])


# ── what becomes a notification ──────────────────────────────
def row_key(r: dict[str, Any]) -> str:
    return f"{r['symbol']}|{r['spec']}|{r['side']}|{'fired' if r.get('fired') else 'setup'}"


def passes(r: dict[str, Any], s: dict[str, Any]) -> bool:
    g = r.get("grade")
    if r.get("watch_only"):  # a retired strategy's setup never alerts, whatever the filters say
        return False
    return (g in GRADES and GRADES.index(g) <= GRADES.index(s["min_grade"]) and r.get("side") in s["sides"]
            and (bool(r.get("fired")) or not s["fired_only"]))


def new_rows(rows: list[dict[str, Any]], prev: set[str], s: dict[str, Any]) -> list[dict[str, Any]]:
    """Rows that pass the filters and were not listed (in this state) by the previous scan, best first (the scan
    already ranks its rows), at most `max_per_scan`."""
    return [r for r in rows if passes(r, s) and row_key(r) not in prev][: s["max_per_scan"]]


def note(r: dict[str, Any], key: str, job: dict[str, Any]) -> dict[str, Any]:
    market, kind, venue = SCANS[key]
    plan = r.get("plan") or {}
    targets = plan.get("targets") or []
    return {"id": hashlib.sha1(f"{row_key(r)}|{r.get('bar_time')}".encode()).hexdigest()[:16],
            "type": "setup", "time": job.get("finished") or time.time(), "scan": key, "market": market, "kind": kind,
            "venue": venue if market == "crypto" else None, "symbol": r["symbol"], "name": r.get("name") or "",
            "side": r["side"], "strategy": r["strategy"], "spec": r["spec"], "tf": r.get("tf"),
            "fired": bool(r.get("fired")), "met": r.get("met"), "total": r.get("total"), "grade": r.get("grade"),
            "risk": r.get("risk"), "rr": r.get("rr"), "strategy_grade": r.get("strategy_grade"),
            "entry": plan.get("entry"), "stop": plan.get("stop"), "target": targets[-1] if targets else None,
            "targets": targets, "bar_time": r.get("bar_time"), "job_id": job.get("job_id"), "read": False}


# ── the feed ─────────────────────────────────────────────────
def feed() -> list[dict[str, Any]]:
    items = _read("feed.json", [])
    return items if isinstance(items, list) else []


def mark_read(ids: list[str] | None = None) -> int:
    """Mark the given notifications read (all when `ids` is None). Returns how many changed."""
    with _lock(blocking=True):
        items, n = feed(), 0
        for it in items:
            if not it.get("read") and (ids is None or it.get("id") in ids):
                it["read"], n = True, n + 1
        _write("feed.json", items)
    return n


def clear() -> None:
    with _lock(blocking=True):
        _write("feed.json", [])


def status() -> dict[str, Any]:
    st = _read("state.json", {})
    return {k: {kk: v.get(kk) for kk in ("started", "finished", "job_id", "error", "found")} for k, v in st.items()
            if k in SCANS}


@contextlib.contextmanager
def _lock(blocking: bool = False) -> Iterator[bool]:
    DIR.mkdir(parents=True, exist_ok=True)
    with (DIR / ".lock").open("w") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        except BlockingIOError:
            yield False
            return
        try:
            yield True
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


# ── one tick ─────────────────────────────────────────────────
def tick(now: float | None = None, start: Any = None, get: Any = None) -> list[dict[str, Any]]:
    """Collect finished watch scans into the feed, then start the scans that are due. Returns the new notifications.
    `start` and `get` default to the Screener's scan.start and scan.get (tests pass fakes)."""
    from edgewise.screener import scan
    other = scan.other_running if start is None else (lambda market, kind: False)  # fakes never read the real jobs
    start, get = start or scan.start, get or scan.get
    now = now or time.time()
    s = settings()
    fresh: list[dict[str, Any]] = []
    with _lock() as got:
        if not got:
            return []
        state = _read("state.json", {})
        for kind in ("swing", "intraday"):  # one crypto scan per kind since 2026-11-29: keep Binance's baseline
            old = [state.pop(f"crypto:{kind}:{v}", None) for v in ("binance", "bybit")]
            if old[0]:
                state.setdefault(f"crypto:{kind}", old[0])
        for key, st in state.items():
            jid = st.get("job_id")
            if key not in SCANS or not jid or st.get("collected") == jid:
                continue
            job = get(jid)
            if job is None or (job.get("status") in ("queued", "running") and now - st.get("started", now) > STALE_JOB):
                st |= {"collected": jid, "error": "the scan stopped without finishing"}
                continue
            if job.get("status") == "error":
                st |= {"collected": jid, "error": job.get("error")}
                continue
            if job.get("status") != "done":
                continue
            res = job.get("result") or {}
            rows = res.get("rows") or []
            prev = set(st.get("keys") or [])  # empty on a key's first scan: its best `max_per_scan` rows are shown
            add = [note(r, key, job) for r in new_rows(rows, prev, s)] if s["enabled"] else []
            cut = partial(res)
            keys = {row_key(r) for r in rows} | (prev if cut else set())  # a cut scan did not see every symbol
            retries = st.get("retries", 0) + 1 if cut else 0
            st |= {"collected": jid, "finished": job.get("finished"), "keys": sorted(keys), "found": len(add),
                   "error": "partial: the data source limited requests" if cut else None, "retries": retries,
                   "retry_at": now + RETRY if cut and retries <= MAX_RETRIES else None}
            fresh += add
        if fresh:
            items = feed()
            seen = {it.get("id") for it in items}
            items = [n for n in fresh if n["id"] not in seen] + items
            _write("feed.json", items[:MAX_FEED])
        if s["enabled"]:
            busy = {source(k) for k, st in state.items()
                    if k in SCANS and st.get("job_id") and st.get("collected") != st.get("job_id")}
            for key, on in s["scans"].items():
                if not on or len(busy) >= MAX_RUNNING or source(key) in busy:
                    continue  # one scan per data source at a time: two on one venue hit its request limit
                st = state.setdefault(key, {})
                market, kind, venue = SCANS[key]
                retry = bool(st.get("retry_at")) and now >= st["retry_at"]
                if not (retry or due(market, kind, st.get("started"), now)):
                    continue
                if market == "crypto" and other(market, kind):  # the forward-testing bot's scan: next minute
                    continue
                try:
                    st |= {"job_id": start(market, kind, venue), "started": now, "error": None, "retry_at": None}
                    busy.add(source(key))
                except Exception as e:  # noqa: BLE001 - a scan that cannot start is shown in the bell's status
                    st |= {"started": now, "error": f"{type(e).__name__}: {str(e)[:160]}"}
        _write("state.json", state)
    return fresh


def _loop() -> None:
    while True:
        try:
            tick()
        except Exception:  # one bad tick must not end the watch
            log.exception("setup watch tick failed")
        time.sleep(TICK)


def start() -> None:
    global _started
    if _started or os.environ.get("EDGEWISE_NO_SCHEDULER"):
        return
    _started = True
    threading.Thread(target=_loop, name="setup-watch", daemon=True).start()

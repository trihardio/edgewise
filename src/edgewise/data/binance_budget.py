"""One request budget for Binance USDT-M futures, shared by every Edgewise process on this machine.

Binance counts per IP: 2,400 request weight a minute (its 429 message says so), and open interest history
(/futures/data/) apart. The app, the scans and the tester are separate processes, so the count lives in a locked file.
- Bulk work (screener table, scans, tester) waits once the shared count reaches BULK_CAP; the chart, quotes and paper
  fills may go on to CAP.
- After a 429 or 418 nobody asks again until Binance's Retry-After has passed: asking on turns a 429 into an IP ban.
Spot (api.binance.com) has its own limit and is not counted here.
"""

from __future__ import annotations

import contextlib
import json
import math
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

from edgewise.core import fcntl_compat as fcntl  # Windows too (D-203)

ROOT = Path(__file__).resolve().parents[3]
STATE = ROOT / "data" / "cache" / "binance_budget.json"
HOST = "fapi.binance.com"
CAP, BULK_CAP = 2300, 1500
PERIOD = {"weight": 60, "data": 300}
DATA_CAP = 900  # /futures/data/ requests per 5 minutes: under the 1,000 per IP
MAX_WAIT = 90.0  # bulk work waits out a full minute, never a ban
_local = threading.local()


class Busy(RuntimeError):
    """Binance's limit is used up or it asked for a pause. Not a DataError: that would read as "no bars this far back"."""

    def __init__(self, left: float) -> None:
        when = "usually within a minute" if left <= MAX_WAIT else f"in about {math.ceil(left / 60)} minutes"
        super().__init__(f"Binance's request limit is full; it should load again {when}")


@contextlib.contextmanager
def bulk() -> Iterator[None]:
    """Requests this thread makes inside wait for room instead of using what is kept for the chart and paper fills."""
    before = getattr(_local, "bulk", False)
    _local.bulk = True
    try:
        yield
    finally:
        _local.bulk = before


def cost(url: str) -> tuple[str, int]:
    """(bucket, cost). Candle and ticker weights as ccxt 4.5.93 lists them for fapiPublic; all-symbol premiumIndex is 10."""
    u = urllib.parse.urlsplit(url)
    q = dict(urllib.parse.parse_qsl(u.query))
    if u.path.startswith("/futures/data/"):
        return "data", 1
    if u.path.endswith("/klines"):
        n = int(q.get("limit") or 500)
        return "weight", 1 if n < 100 else 2 if n < 500 else 5 if n <= 1000 else 10
    if "symbol" not in q:
        return "weight", 40 if u.path.endswith("/ticker/24hr") else 10 if u.path.endswith("/premiumIndex") else 1
    return "weight", 1


def _update(bucket: str, change: Callable[[dict[str, float], float], Any]) -> Any:
    """Run `change(entry, now)` on the bucket's entry under a lock every process takes, then save it."""
    STATE.parent.mkdir(parents=True, exist_ok=True)
    with STATE.open("a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # released when the file closes
        f.seek(0)
        try:
            state = json.loads(f.read() or "{}")
        except ValueError:
            state = {}
        now = time.time()
        entry = state.setdefault(bucket, {"window": 0, "used": 0, "until": 0.0})
        window = int(now // PERIOD[bucket])
        if entry["window"] != window:
            entry.update(window=window, used=0)
        out = change(entry, now)
        f.seek(0)
        f.truncate()
        f.write(json.dumps(state))
    return out


def reserve(url: str) -> None:
    """Take this request's cost from the shared budget: bulk work waits for room, anything else raises Busy."""
    bucket, n = cost(url)
    is_bulk = getattr(_local, "bulk", False)
    cap = DATA_CAP if bucket == "data" else BULK_CAP if is_bulk else CAP

    def take(e: dict[str, float], now: float) -> float:
        if e["until"] > now:
            return e["until"] - now
        if e["used"] + n <= cap:
            e["used"] += n
            return 0.0
        return (e["window"] + 1) * PERIOD[bucket] - now + 0.5

    while (left := _update(bucket, take)) > 0:
        if not is_bulk or bucket == "data" or left > MAX_WAIT:
            raise Busy(left)
        time.sleep(min(left, 5.0))


def observe(url: str, headers: Any) -> None:
    """Raise the count to what Binance reports: it also sees requests made outside Edgewise."""
    used = str((headers or {}).get("X-MBX-USED-WEIGHT-1M") or "")
    if cost(url)[0] == "weight" and used.isdigit():
        _update("weight", lambda e, now: e.update(used=max(e["used"], int(used))))


def blocked(url: str, headers: Any) -> Busy:
    """Binance answered 429 or 418: stop every process until Retry-After (else the next window). Returns the error."""
    bucket = cost(url)[0]
    after = str((headers or {}).get("Retry-After") or "")

    def stop(e: dict[str, float], now: float) -> float:
        until = now + int(after) if after.isdigit() else (e["window"] + 1) * PERIOD[bucket] + 1
        e["until"] = max(e["until"], until)
        return e["until"] - now
    return Busy(_update(bucket, stop))


def urlopen(req: urllib.request.Request, timeout: float) -> Any:
    """urllib's urlopen; requests to Binance futures go through the budget."""
    url = req.full_url
    if urllib.parse.urlsplit(url).hostname != HOST:
        return urllib.request.urlopen(req, timeout=timeout)
    reserve(url)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        if e.code in (418, 429):
            raise blocked(url, e.headers) from e
        raise
    observe(url, getattr(r, "headers", None))
    return r


def guard(ex: Any) -> None:
    """Send a ccxt client's Binance futures requests through the budget. shortcut: the client's last headers are shared
    by threads, so a count can come from a neighbour's reply; it only ever raises ours. Go per-thread with the client."""
    import ccxt
    fetch = ex.fetch

    def guarded(url: str, method: str = "GET", headers: Any = None, body: Any = None) -> Any:
        if urllib.parse.urlsplit(url).hostname != HOST:
            return fetch(url, method, headers, body)
        reserve(url)
        try:
            out = fetch(url, method, headers, body)
        except (ccxt.DDoSProtection, ccxt.RateLimitExceeded) as e:  # how ccxt reports 418 and 429
            raise blocked(url, ex.last_response_headers) from e
        observe(url, ex.last_response_headers)
        return out
    ex.fetch = guarded

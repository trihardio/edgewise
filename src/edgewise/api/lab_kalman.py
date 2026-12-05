"""Quant → Models → Kalman filter: one route. Included by api/app.py as `lab_kalman.router`."""

from __future__ import annotations

import threading
import time
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import DataError
from edgewise.quant import kalman

router = APIRouter(prefix="/api/lab/kalman")
TTL_LIVE, TTL_CLOSED = 30.0, 300.0  # a live series is re-read twice a minute; a closed market's last session does not change
_cache: dict[Any, tuple[float, Any]] = {}
_lock = threading.Lock()
_keyed: dict[Any, threading.Lock] = {}


def _cached(key: Any, fn):
    """In-process TTL cache with one load per key at a time. Errors are not cached."""
    with _lock:
        if len(_keyed) > 256:  # shortcut: wipe instead of LRU, fine for one user
            _keyed.clear()
            _cache.clear()
        gate = _keyed.setdefault(key, threading.Lock())
    with gate:
        with _lock:
            hit = _cache.get(key)
        if hit and time.monotonic() < hit[0]:
            return hit[1]
        value = fn()
        ttl = TTL_LIVE if value["live"] else TTL_CLOSED
        with _lock:
            _cache[key] = (time.monotonic() + ttl, value)
        return value


@router.get("/symbols")
def symbols() -> JSONResponse:
    """The picker: symbol, name, group. Crypto runs live; every other symbol replays its last session while shut."""
    return JSONResponse([{"symbol": s, "name": n, "group": g} for s, n, g in kalman.SYMBOLS])


@router.get("/series")
def series(symbol: str = Query(..., min_length=3, max_length=40), session: int = Query(0, ge=0, le=100)) -> JSONResponse:
    """Observations (log price in basis points from the window's first price), the auto-tuned q and r, the filtered
    history, the end state and a 16-step forecast. `session` picks an older window of a closed market's bars (0 = the
    latest; the page's "New series"); a live series ignores it."""
    if not kalman.known(symbol):
        raise HTTPException(404, f"{symbol} is not in the Kalman list.")
    try:
        return JSONResponse(sanitize(_cached(("series", symbol, session), lambda: kalman.series(symbol, session))))
    except (DataError, ValueError) as e:
        raise HTTPException(502, str(e)[:300]) from e
    except Exception as e:  # a source failing must not be a 500 with a stack trace
        raise HTTPException(502, f"The data source did not answer ({type(e).__name__}). Try again in a minute.") from e

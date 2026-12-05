"""Quant → Models → Correlation: the live matrix and the symbol lists. Included by api/app.py as `lab_corr.router`."""

from __future__ import annotations

import threading
import time
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import DataError
from edgewise.quant import corr

router = APIRouter(prefix="/api/lab/corr")
TTL = 60.0  # the matrix is rebuilt at most once a minute: the sources are polled no faster than that
_cache: dict[Any, tuple[float, Any]] = {}
_lock = threading.Lock()
_gates: dict[Any, threading.Lock] = {}


def _cached(key: Any, fn):
    """In-process TTL cache with one build per key at a time. Errors are not cached."""
    with _lock:
        if len(_gates) > 64:
            _gates.clear()
            _cache.clear()
        gate = _gates.setdefault(key, threading.Lock())
    with gate:
        with _lock:
            hit = _cache.get(key)
        if hit and time.monotonic() < hit[0]:
            return hit[1]
        value = fn()
        with _lock:
            _cache[key] = (time.monotonic() + TTL, value)
        return value


@router.get("/presets")
def presets() -> JSONResponse:
    """The two symbol lists: the 30-symbol cross-market set and the IDX daily set."""
    return JSONResponse({k: [{"symbol": s, "label": lbl, "group": g, "name": n} for s, lbl, g, n in v]
                         for k, v in corr.PRESETS.items()})


@router.get("/matrix")
def matrix(preset: Literal["cross", "idx"] = "cross", tf: Literal["1m", "5m", "15m"] = "1m",
           n: int = Query(120), mode: Literal["live", "session"] = "live") -> JSONResponse:
    """Pearson r of one-bar log returns over the last `n` returns. `live` leaves out any symbol whose market is shut
    (stale last bar); `session` shows every symbol on the latest window they traded together (not a live reading).
    The IDX preset is daily and ignores `tf`."""
    if n not in corr.NS:
        raise HTTPException(422, f"n must be one of {', '.join(map(str, corr.NS))}.")
    try:
        return JSONResponse(sanitize(_cached((preset, tf, n, mode), lambda: corr.build(preset, tf, n, mode))))
    except (DataError, ValueError) as e:
        raise HTTPException(502, str(e)[:300]) from e
    except Exception as e:  # a source failing must not be a 500 with a stack trace
        raise HTTPException(502, f"A data source did not answer ({type(e).__name__}). Try again in a minute.") from e

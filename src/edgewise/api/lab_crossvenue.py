"""Quant > Models > Cross-venue: Polymarket "largest company" odds against a Monte Carlo of the six stocks.

GET only, no key, free public sources (Polymarket gamma and clob, Yahoo). Everything is computed once a minute and shared:
the three routes read the same cached `compute()`. Maths and choices: edgewise/quant/crossvenue.py.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from edgewise.data.market import DataError
from edgewise.quant import crossvenue

router = APIRouter(prefix="/api/lab/crossvenue", tags=["lab"])
TTL = 60  # seconds: Polymarket and Yahoo are polled at most once a minute
_cache: dict[str, tuple[float, Any]] = {}
_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def _ttl(key: str, seconds: float, fn: Callable[[], Any]) -> Any:
    """In-process cache; a second caller waits for the first instead of repeating the fetch."""
    with _guard:
        lock = _locks.setdefault(key, threading.Lock())
    with lock:
        hit = _cache.get(key)
        if hit and time.monotonic() - hit[0] < seconds:
            return hit[1]
        value = fn()
        _cache[key] = (time.monotonic(), value)
        return value


def _computed() -> dict:
    return _ttl("compute", TTL, crossvenue.compute)


def _serve(key: str, build: Callable[[dict], Any]) -> JSONResponse:
    """A source that fails is a 502 with the reason, never an empty chart."""
    try:
        return JSONResponse(_ttl(key, TTL, lambda: build(_computed())))
    except HTTPException:
        raise
    except (DataError, ValueError) as e:
        raise HTTPException(502, str(e)) from e
    except Exception as e:
        raise HTTPException(502, f"Polymarket or Yahoo did not answer ({type(e).__name__}). Try again in a minute.") from e


@router.get("/summary")
def summary() -> JSONResponse:
    """The event, one card per company (Polymarket YES, model chance, edge in points, z), the model's inputs."""
    return _serve("summary", crossvenue.summary)


@router.get("/history")
def history(days: int = Query(30, ge=0, le=400, description="0 = since the event began")) -> JSONResponse:
    """Hourly series per company: Polymarket YES, model, edge, de-meaned edge, z (thinned to about 900 rows)."""
    return _serve(f"history:{days}", lambda c: crossvenue.history(c, days or None))


@router.get("/reversion")
def reversion() -> JSONResponse:
    """What followed each first crossing of |z| > 2: how often |z| fell back under 1, and the move in Polymarket's price."""
    return _serve("reversion", lambda c: c["reversion"])

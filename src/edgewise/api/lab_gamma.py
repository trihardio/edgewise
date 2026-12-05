"""Quant → Models → Gamma scalping (quant/gamma.py): one session of a delta-hedged long straddle through ten expiries,
and the measured variance risk premium behind it. GET only. Answers are cached in-process: intraday bars and option
chains are asked at most once every ten minutes, the study at most every six hours."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import DataError, load_ohlcv
from edgewise.quant import gamma as G

router = APIRouter(prefix="/api/lab/gamma")
TTL = {"bars": 600, "iv": 600, "session": 600, "study": 6 * 3600}
MAX_ENTRIES = 200  # every IV-slider position is its own answer; keep the newest
_cache: dict[tuple[Any, ...], tuple[float, Any]] = {}
_lock = threading.Lock()


def _cached(key: tuple[Any, ...], ttl: float, fn: Callable[[], Any]) -> Any:
    with _lock:
        hit = _cache.get(key)
        if hit and time.monotonic() - hit[0] < ttl:
            return hit[1]
    value = fn()
    with _lock:
        _cache[key] = (time.monotonic(), value)
        while len(_cache) > MAX_ENTRIES:
            _cache.pop(min(_cache, key=lambda k: _cache[k][0]))
    return value


def _run(fn: Callable[[], Any]) -> Any:
    """A source that fails or has no data is a 502 with the reason, never an empty chart."""
    try:
        return sanitize(fn())
    except HTTPException:
        raise
    except (DataError, ValueError) as e:
        raise HTTPException(502, str(e)) from e
    except Exception as e:
        raise HTTPException(502, f"The data source did not answer ({type(e).__name__}). Try again in a minute.") from e


def _key(symbol: str) -> str:
    key = symbol.upper().split(":")[-1]
    if key not in G.SYMBOLS:
        raise HTTPException(400, f"Unknown symbol '{symbol[:20]}'. Known: {', '.join(G.SYMBOLS)}.")
    return key


def _bars(key: str) -> tuple[Any, str, int]:
    today = date.today()
    return _cached(("bars", key, today), TTL["bars"], lambda: G.minutes(G.SYMBOLS[key], today))


def _iv(key: str, day: date) -> dict[str, Any]:
    """The session's IV where an index gives it (VIX, VXN: the close before), else today's chain."""
    return G.index_iv(key, day) or G.chain_iv(key)


@router.get("/sessions")
def sessions(symbol: str = "NVDA") -> Any:
    """Dates the bar source has for `symbol`, newest first."""
    key = _key(symbol)

    def build() -> dict[str, Any]:
        bars, src, sec = _bars(key)
        days = sorted({d.isoformat() for d in bars.index.date}, reverse=True)
        return {"symbol": key, "symbols": list(G.SYMBOLS), "source": src, "bar_seconds": sec, "sessions": days,
                "latest": days[0], "bands": G.BANDS, "lanes": list(G.LANES)}

    return _run(build)


@router.get("/session")
def session(symbol: str = "NVDA", day: str | None = Query(None, alias="date"), band: str = "standard",
            iv: float | None = Query(None, ge=0.03, le=3.0)) -> Any:
    """One session through every lane. `iv` (annual, 0.41 = 41%) replaces the sourced implied vol when given."""
    key = _key(symbol)
    if band not in G.BANDS:
        raise HTTPException(400, f"Unknown band '{band[:20]}'. Known: {', '.join(G.BANDS)}.")

    def build() -> dict[str, Any]:
        bars, src, sec = _bars(key)
        days = set(bars.index.date)
        try:
            d = date.fromisoformat(day) if day else max(days)
        except ValueError:
            raise HTTPException(400, "The date must look like 2026-12-04.") from None
        if d not in days:
            raise HTTPException(400, f"{src} has no {key} session on {d.isoformat()}; pick one of the listed dates.")
        try:
            sourced = _cached(("iv", key, d if key in G.IV_INDEX else None), TTL["iv"], lambda: _iv(key, d))
            why = ""
        except Exception as e:  # noqa: BLE001 - the slider can still set one
            sourced, why = None, str(e)[:160]
        if iv is None and sourced is None:
            raise HTTPException(502, f"No implied vol source answered ({why}).")
        try:
            daily = load_ohlcv(G.SYMBOLS[key], "1d", start=(d - timedelta(days=14)).isoformat(),
                               end=(d + timedelta(days=1)).isoformat(), use_cache=False)
        except DataError:
            daily = None  # the close-to-close move is then left out, the rest stands
        fine = G.fine_session(G.SYMBOLS[key], d)
        if fine:
            bars, src, sec = fine
        return G.session(key, bars, src, sec, d, iv if iv is not None else sourced["iv"], sourced, band, daily)

    return _run(lambda: _cached(("session", key, day, band, iv), TTL["session"], build))


@router.get("/study")
def study() -> Any:
    """How often a delta-hedged long straddle beats its decay: SPY daily since 1993 and the intraday sessions on hand,
    VIX as the implied vol (a proxy that sits above at-the-money IV by the skew, so three scales are shown)."""

    def build() -> dict[str, Any]:
        from edgewise.quant.data import closes

        spy = load_ohlcv("AMEX:SPY", "1d", start="1993-01-01")["close"]
        vix = closes("^VIX")
        bars, src, sec = _bars("SPY")
        return {"proxy": "VIX close (S&P 500 30-day implied vol) for SPY; 0.9x and 0.8x VIX show how much the answer leans on it",
                "daily": [G.study_daily(spy, vix, s) for s in (1.0, 0.9, 0.8)],
                "sessions": {**G.study_sessions(bars, sec, vix, 0.0), "source": src}}

    return _run(lambda: _cached(("study",), TTL["study"], build))

"""Quant -> Models -> GARCH: the page's data. GET only. The 15-minute cache lives in `edgewise.quant.garch.get`, so the bot tool
(`garch.forecast`) and this route share one computation per asset."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import DataError
from edgewise.quant import garch

router = APIRouter(prefix="/api/lab/garch")


@router.get("/assets")
def assets() -> list[dict[str, Any]]:
    """The assets the page can model, with the trading days a year used to annualise (252, or 365 for crypto)."""
    return [{"key": k, "name": a["name"], "symbol": a["symbol"], "cal": a["cal"], "tz": a["tz"], "ann": garch.ann_of(a["cal"])}
            for k, a in garch.ASSETS.items()]


@router.get("")
def model(asset: str = "IHSG") -> JSONResponse:
    """Four fitted models (GARCH and GJR-GARCH, normal and Student-t) on one asset's closed daily bars: parameters with standard
    errors, forecasts, news impact, residual tests, VaR with backtests, and the walk-forward score against EWMA and the 21-day window."""
    key = asset.strip().upper()
    if key not in garch.ASSETS:
        raise HTTPException(404, f"Unknown asset '{asset[:20]}'. Known: {', '.join(garch.ASSETS)}.")
    try:
        return JSONResponse(sanitize(garch.get(key)))
    except (DataError, ValueError) as e:
        raise HTTPException(502, str(e)) from e
    except Exception as e:
        raise HTTPException(502, f"The data source did not answer ({type(e).__name__}). Try again in a minute.") from e

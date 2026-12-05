"""Quant -> Models -> PCA routes (GET only). Daily bars move once a day, so every answer is kept an hour in memory;
one build per key at a time, so two tabs asking for the same dataset share one load. Maths: edgewise.quant.pca."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from edgewise.data.market import DataError
from edgewise.quant import pca

router = APIRouter(prefix="/api/lab/pca", tags=["lab-pca"])

TTL = 3600
MAX_KEPT = 48  # three-series asks are free-form, so the memory is bounded
_kept: dict[str, tuple[float, dict[str, Any]]] = {}
_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def _cached(key: str, build: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    with _guard:
        lock = _locks.setdefault(key, threading.Lock())
    with lock:
        hit = _kept.get(key)
        if hit and time.monotonic() - hit[0] < TTL:
            return hit[1]
        try:
            out = build()
        except ValueError as e:  # a bad ask
            raise HTTPException(422, str(e)) from e
        except DataError as e:  # the data source has nothing for it
            raise HTTPException(404, str(e)) from e
        except Exception as e:
            raise HTTPException(502, f"The data source failed: {type(e).__name__}: {str(e)[:160]}") from e
        with _guard:
            if len(_kept) >= MAX_KEPT:
                _kept.pop(min(_kept, key=lambda k: _kept[k][0]))
            _kept[key] = (time.monotonic(), out)
        return out


@router.get("/datasets")
def datasets() -> list[dict[str, Any]]:
    """The datasets, each with its symbols, one line about it and the method that suits it."""
    return pca.datasets()


@router.get("/run")
def run(dataset: str = Query(pattern="^[a-z]{2,12}$"), method: str = Query("corr", pattern="^(corr|cov)$")) -> dict[str, Any]:
    """Eigenvalues, loadings, scores, noise edge, rolling PC1 share and half-sample check for one dataset."""
    return _cached(f"run|{dataset}|{method}", lambda: pca.run(dataset, method))


@router.get("/three")
def three(symbols: str = Query(max_length=120), method: str = Query("corr", pattern="^(corr|cov)$")) -> dict[str, Any]:
    """PCA of three symbols (comma separated, TradingView style): each day is one point (r1, r2, r3)."""
    syms = [s for s in symbols.split(",") if s.strip()]
    try:
        key = "three|" + ",".join(pca.check_symbol(s) for s in syms) + "|" + method
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    return _cached(key, lambda: pca.three(syms, method))

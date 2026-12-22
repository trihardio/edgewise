"""Listing days for X2.

Binance coin: the first daily bar of its Binance SPOT USDT pair (data/cache/binance_vision/spot_1d, the archive's first
day; cache ends 2026-11-27), names tried as the live `_spot_start` does (the perp's own base first, then without a
1000000 / 1000 / 1M prefix). No spot pair: no listing day (the live rule never trades it).
Bybit-only coin (lead's definition for this phase): its first Bybit bar.
"""
from __future__ import annotations

from functools import lru_cache

import pandas as pd

import lib

SPOT = lib.ROOT / "data" / "cache" / "binance_vision" / "spot_1d"


@lru_cache(maxsize=None)
def spot_first(pair: str) -> pd.Timestamp | None:
    p = SPOT / f"{pair}.parquet"
    if not p.exists():
        return None
    d = pd.read_parquet(p, columns=["close"])
    return pd.Timestamp(d.index[0]).tz_convert("UTC")


def binance_listing(perp_sym: str) -> tuple[pd.Timestamp | None, str | None]:
    name = perp_sym.removesuffix("USDT")
    bases = [name]
    for prefix in ("1000000", "1000", "1M"):
        if name.startswith(prefix) and len(name) > len(prefix):
            bases.append(name.removeprefix(prefix))
            break
    for b in bases:
        f = spot_first(f"{b}USDT")
        if f is not None:
            return f, f"{b}USDT"
    return None, None

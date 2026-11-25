"""Trend lines as a detector: the straight line through the last two confirmed swings, read at the current bar.

Rules: CreepyStocks "Mengenal Tools Teknikal" (Part I): an up trend line joins rising lows (higher lows) and acts as
moving support; a down trend line joins falling highs (lower highs) and acts as moving resistance.
Note: vault/10-Strategies/Concepts/Trend Line.md

Causal: a swing is a fractal of n bars each side, so it is only used n bars after it happened. The line is straight
on an arithmetic (linear) price scale; a line drawn on a log chart is a different line.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from edgewise.ta.structure import _pivots


def trendline(df: pd.DataFrame, side: str = "up", n: int = 5) -> pd.Series:
    """Price of the trend line at each bar. side='up': through the last two confirmed swing lows, only while the
    second is higher. side='down': through the last two confirmed swing highs, only while the second is lower.
    NaN when the last two swings do not slope that way."""
    if side not in ("up", "down"):
        raise ValueError("trendline side must be 'up' or 'down'")
    up = side == "up"
    v = _pivots(df["low"] if up else df["high"], n, "low" if up else "high").to_numpy(dtype=float)
    out = np.full(len(v), np.nan)
    a: tuple[int, float] | None = None
    b: tuple[int, float] | None = None
    for i in range(len(v)):
        if not np.isnan(v[i]):
            a, b = b, (i - n, v[i])  # the swing itself sits n bars before its confirmation
        if a and b and ((b[1] > a[1]) if up else (b[1] < a[1])):
            out[i] = b[1] + (b[1] - a[1]) / (b[0] - a[0]) * (i - b[0])
    return pd.Series(out, index=df.index)

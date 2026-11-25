"""Position Cost Distribution (PCD, also called CYQ or chip distribution): an estimate of the price every share
outstanding was last bought at, built from daily bars and the share count. No holder records are used.

Method (AlphaViz, "Position Cost Distribution", TradingView open-source script 25py1UVB, 2023-09-20):
all shares start spread over the first bar's range; on each later bar every price row hands over
volume / shares of what it holds, and the bar's volume is spread evenly over that bar's high-low range.
The turnover base is total shares outstanding, as in that script.

Check (2026-11-24): AYAM, 125 daily bars to 20 Nov 2026, 4.0B shares, 100 rows gives an average cost of 391.63
against 391.72 in a CreepyStocks report built on the same method.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

WINDOW = 125  # daily bars, about six months of sessions
ROWS = 100


def position_cost(df: pd.DataFrame, shares: float, window: int = WINDOW, rows: int = ROWS) -> dict[str, Any] | None:
    """`df`: daily open/high/low/close/volume (lowercase), oldest first, closed bars only. None without data."""
    w = df.dropna(subset=["high", "low", "close"]).iloc[-window:]
    if len(w) < 2 or not shares or shares <= 0:
        return None
    lo, hi = float(w["low"].min()), float(w["high"].max())
    if hi <= lo:
        return None
    edges = np.linspace(lo, hi, rows + 1)
    mid = (edges[:-1] + edges[1:]) / 2
    held: np.ndarray | None = None
    for h, low, c, v in w[["high", "low", "close", "volume"]].itertuples(index=False):
        overlap = np.clip(np.minimum(edges[1:], h) - np.maximum(edges[:-1], low), 0, None)
        if overlap.sum() > 0:
            spread = overlap / overlap.sum()
        else:  # a bar with no range trades at one price
            spread = (np.arange(rows) == np.abs(mid - c).argmin()).astype(float)
        v = float(v) if np.isfinite(v) else 0.0
        held = spread * shares if held is None else held * (1 - min(v / shares, 1.0)) + spread * v
    assert held is not None
    total = float(held.sum())
    close = float(w["close"].iloc[-1])
    avg = float((mid * held).sum() / total)
    has = mid[held > total * 1e-6]
    return {
        "as_of": w.index[-1], "window": len(w), "shares": shares, "close": close,
        "average": avg, "pct_above": 100 * (close / avg - 1),
        "profit_ratio": 100 * float(held[mid <= close].sum() / total),  # share of holdings bought at or below the close
        "low": float(has.min()), "high": float(has.max()),
        "rows": [{"price": float(p), "shares": float(s)} for p, s in zip(mid, held, strict=True)],
    }

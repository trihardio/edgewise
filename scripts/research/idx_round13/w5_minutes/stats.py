"""W5 shared figures: day-clustered bootstrap, profit factor, break-even win rate, demo drawdown (1% risk a trade)."""
from __future__ import annotations

import numpy as np
import pandas as pd

B = 5000


def boot_mean(x: np.ndarray, day: np.ndarray, seed: int = 7) -> tuple[float, float]:
    """5th and 95th percentile of the mean, resampling whole days (clusters) with replacement."""
    df = pd.DataFrame({"x": x, "d": day}).groupby("d")["x"].agg(["sum", "count"])
    s, n = df["sum"].to_numpy(float), df["count"].to_numpy(float)
    if len(s) < 2:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(s), size=(B, len(s)))
    m = s[idx].sum(1) / n[idx].sum(1)
    return float(np.percentile(m, 5)), float(np.percentile(m, 95))


def pf(r: np.ndarray) -> float:
    g, lo = r[r > 0].sum(), -r[r < 0].sum()
    return float(g / lo) if lo > 0 else float("inf")


def breakeven_wr(r: np.ndarray) -> float:
    w, lo = r[r > 0], -r[r <= 0]
    if not len(w) or not len(lo):
        return float("nan")
    return float(100 * lo.mean() / (w.mean() + lo.mean()))


def demo_dd(r: np.ndarray) -> tuple[float, float]:
    """Return % and max drawdown % of an account risking 1% of equity a trade, trades in the order given."""
    eq = np.cumprod(1 + 0.01 * np.asarray(r, float))
    if not len(eq):
        return 0.0, 0.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    return float(100 * (eq[-1] - 1)), float(100 * (1 - eq / peak).max())


def without_best_symbols(df: pd.DataFrame, col: str, share: float = 0.05) -> float:
    s = df.groupby("symbol")[col].sum().sort_values(ascending=False)
    k = max(1, int(np.ceil(share * len(s))))
    keep = df[~df["symbol"].isin(s.index[:k])]
    return float(keep[col].mean()) if len(keep) else float("nan")


def without_best_month(df: pd.DataFrame, col: str, date: str) -> float:
    m = df[date].dt.to_period("M")
    s = df.groupby(m)[col].sum()
    return float(df[m != s.idxmax()][col].mean()) if len(s) > 1 else float("nan")

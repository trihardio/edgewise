"""Shared loaders and small statistics for the coin-pick lab."""
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
RS = H.parents[1]
coins = pd.read_parquet(H / "data/coins.parquet")
keys = coins.key.tolist()
days = pd.date_range("2020-01-01", "2026-12-21")
SIDE = coins.side.to_numpy("float32")
FILL = 28  # hours after 00:00 UTC of the signal day: 04:00 UTC the day after


def daily(k):
    x = pd.read_parquet(H / f"data/daily_{k}.parquet")
    x.index = x.index.tz_localize(None)
    return x.reindex(index=days, columns=keys).to_numpy("float32")


def scores(*names):
    z = np.load(H / "data/scores.npz", allow_pickle=True)
    return {n: z[n] for n in names}


def pct(x, mask=None):
    """Cross-sectional percentile rank by day, 0 to 1."""
    x = np.where(mask, x, np.nan) if mask is not None else x
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy("float32")


def nw(x, lag):
    """Mean and its Newey-West t (daily rows whose windows overlap by `lag` days)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 30:
        return np.nan, np.nan, n
    e = x - x.mean()
    v = e @ e / n
    for k in range(1, min(lag, n - 1) + 1):
        v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return x.mean(), x.mean() / np.sqrt(max(v, 1e-18) / n), n


def st(r):
    r = pd.Series(r).dropna()
    e = (1 + r).cumprod()
    return dict(cagr=round(100 * (float(e.iloc[-1]) ** (365 / len(r)) - 1), 1), sharpe=round(float(r.mean() / r.std() * 365 ** .5), 2), dd=round(float(100 * (1 - e / e.cummax().clip(lower=1)).max()), 1),
                green=(round(float(100 * (r > 0).mean())), round(float(100 * (r.resample("W").sum() > 0).mean())), round(float(100 * (r.resample("ME").sum() > 0).mean()))), worst=round(float(100 * r.min()), 1),
                yr={int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in r.groupby(r.index.year)})

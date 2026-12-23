"""Walk-forward scoring shared by the horizon studies (markets, IDX stocks, coins). Rules: PREREG.md."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from lemma.brief import horizons as hz

LV = np.array(hz.LEVELS)
MIXES = [(a, b, r) for a in (0, .1, .2, .35, .5, .7, .9, 1) for b in (0, .15, .3, .5, .7, 1) for r in ("slow", "all")
         if a + b < 1 or (a + b == 1 and r == "slow")]


def pinball(y, q):
    """Mean over levels of the quantile loss. y (n,), q (n, 5)."""
    d = y[:, None] - q
    return np.maximum(LV * d, (LV - 1) * d).mean(1)


def rows(x: pd.Series, h: int, step: int) -> pd.DataFrame:
    """One row per forecast date: move `y` over the next h steps and the date it is final (`end`)."""
    p = hz.parts(x)
    d = p.assign(y=x.shift(-h) - x, end=pd.Series(x.index, x.index).shift(-h))
    return d.iloc[::step].dropna(subset=["fast", "medium", "slow"])


def quant(z, n_eff, fam, k):
    """Own quantiles blended with the family's by the number of non-overlapping periods."""
    if len(z) < 30:
        return fam
    own = np.quantile(z, LV)
    return own if fam is None else (own * n_eff + fam * k) / (n_eff + k) if n_eff + k else own


def walk(d: pd.DataFrame, h: int, step: int, scale: str, k: float, years) -> np.ndarray:
    """Quantile forecasts for every row of a family frame (columns key, date, end, y and `scale`), refreshed each January."""
    z, out = (d["y"] / d[scale]).to_numpy(), np.full((len(d), 5), np.nan)
    date, end, key = d["date"].to_numpy(), d["end"].to_numpy(), d["key"].to_numpy()
    for yr in years:
        t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr + 1}-01-01")
        past, now = (end < t0) & np.isfinite(z), (date >= t0) & (date < t1)
        if past.sum() < 100 or not now.any():
            continue
        fam = np.quantile(z[past], LV)
        for m in np.unique(key[now]):
            mine = past & (key == m)
            i = now & (key == m)
            q = quant(z[mine], mine.sum() * min(step, h) / h, fam, k)
            out[i] = q * d[scale].to_numpy()[i][:, None]
    return out


def logit(x, y, w, ridge):
    x1 = np.c_[np.ones(len(x)), x]

    def f(b):
        e = x1 @ b
        return (w * (np.logaddexp(0, e) - y * e)).sum() / w.sum() + ridge * (b[1:] ** 2).sum() / 2, \
            x1.T @ (w * (1 / (1 + np.exp(-e)) - y)) / w.sum() + ridge * np.r_[0, b[1:]]
    return minimize(f, np.zeros(x1.shape[1]), jac=True, method="L-BFGS-B").x


def chance(d: pd.DataFrame, cols, h: int, step: int, years, ridge=0.1, k=10):
    """(baseline, model) chance of up for every row, refitted each January on finished outcomes."""
    base, mod = np.full(len(d), np.nan), np.full(len(d), np.nan)
    date, end, key = d["date"].to_numpy(), d["end"].to_numpy(), d["key"].to_numpy()
    up, ok = (d["y"] > 0).to_numpy(float), d["y"].notna().to_numpy()
    x = d[cols].to_numpy(float)
    for yr in years:
        t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr + 1}-01-01")
        past, now = (end < t0) & ok, (date >= t0) & (date < t1)
        if past.sum() < 200 or not now.any():
            continue
        fam = up[past].mean()
        for m in np.unique(key[now]):
            mine = past & (key == m)
            n = mine.sum() * min(step, h) / h
            base[now & (key == m)] = ((up[mine].mean() if mine.any() else fam) * n + fam * k) / (n + k)
        seen = np.isfinite(x[past]).sum(0) > 1  # a signal with no history yet stays at its average, zero
        mu, sd = np.zeros(x.shape[1]), np.ones(x.shape[1])
        mu[seen], sd[seen] = np.nanmean(x[past][:, seen], 0), np.nanstd(x[past][:, seen], 0) + 1e-9
        x_ = np.where(seen, x, np.nan)
        zx = np.nan_to_num((x_ - mu) / sd).clip(-4, 4)  # a missing signal counts as average
        b = logit(zx[past], up[past], np.ones(past.sum()), ridge)
        mod[now] = 1 / (1 + np.exp(-(b[0] + zx[now] @ b[1:])))
    return base, (base + mod) / 2


def boot(date, diff, h_days: float, runs=2000, seed=7):
    """90% interval of the mean of `diff`, resampling whole blocks of dates at least one span long."""
    s = pd.Series(diff).groupby(pd.DatetimeIndex(date)).agg(["sum", "size"])
    size = max(h_days, 30)
    b = ((s.index - s.index[0]).days // size).astype(int)
    g = s.groupby(b).sum().to_numpy(float)
    if len(g) < 2:  # one block cannot say how much luck moves the mean
        return -np.inf, np.inf, len(g)
    rng = np.random.default_rng(seed)
    i = rng.integers(0, len(g), (runs, len(g)))
    m = g[i, 0].sum(1) / g[i, 1].sum(1)
    return float(np.quantile(m, .05)), float(np.quantile(m, .95)), len(g)

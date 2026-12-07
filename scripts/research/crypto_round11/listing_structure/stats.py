"""Statistics for the listing-structure family: R with real funding, the protocol summary, the paired tests, random
controls and the gate. Builds on round 10 `existing_exec/lib.stats` (imported by run.py) so numbers match round 10."""

from __future__ import annotations

import numpy as np
import pandas as pd

import run

r10 = run.r10


def add_r(t: pd.DataFrame) -> pd.DataFrame:
    """Round 10 analyze.add_r: R = engine R + real funding R; on the 2x twin paid funding is doubled, received kept."""
    t = t.copy()
    f = t["fund_r"].fillna(0.0)
    t["R"] = t["r"] + np.where(t["x2"], np.where(f < 0, 2 * f, f), f)
    return t


def kept_vs_dropped(R: np.ndarray, keep: np.ndarray, day) -> tuple[float, float]:
    """Mean R of kept minus dropped trades, t from OLS on a kept dummy with CR1 standard errors clustered by entry day."""
    R, k = np.asarray(R, float), np.asarray(keep, bool)
    if k.all() or not k.any():
        return float("nan"), float("nan")
    X = np.column_stack([np.ones(len(R)), k.astype(float)])
    b = np.linalg.solve(X.T @ X, X.T @ R)
    u = R - X @ b
    bread = np.linalg.inv(X.T @ X)
    g = pd.Index(pd.DatetimeIndex(day).normalize())
    meat = np.zeros((2, 2))
    groups = pd.Series(np.arange(len(R))).groupby(g.to_numpy()).indices
    for ix in groups.values():
        s = X[ix].T @ u[ix]
        meat += np.outer(s, s)
    G, N = len(groups), len(R)
    if G < 3:
        return float(b[1]), float("nan")
    V = bread @ meat @ bread * G / (G - 1) * (N - 1) / (N - 2)
    return float(b[1]), float(b[1] / np.sqrt(V[1, 1]))


def per_listing(a: pd.DataFrame, p: pd.DataFrame) -> tuple[float, float, int]:
    """Per listing (coin): version's summed R minus parent's summed R (a listing missing on one side sums to 0);
    mean difference, its t across listings, and the number of listings."""
    x = a.groupby("symbol")["R"].sum()
    y = p.groupby("symbol")["R"].sum()
    d = x.reindex(x.index.union(y.index), fill_value=0.0) - y.reindex(x.index.union(y.index), fill_value=0.0)
    n = len(d)
    if n < 3 or d.std(ddof=1) == 0:
        return float(d.mean()) if n else float("nan"), float("nan"), n
    return float(d.mean()), float(d.mean() / (d.std(ddof=1) / np.sqrt(n))), n


def summary(t1: pd.DataFrame, t2: pd.DataFrame, years: float) -> dict:
    """round 10 lib.stats on 1x trades with the 2x average from the 2x run, plus total R a year, the average net price
    move of a trade (R x stop distance / entry) and the result without the best 10 coins."""
    if t1.empty:
        return {"trades": 0}
    s = r10.stats(t1.assign(R2=np.nan), years)
    s["avg_r_2x"] = round(float(t2["R"].mean()), 4) if len(t2) else None
    s["total_r_per_year"] = round(float(t1["R"].sum()) / years, 2)
    s["avg_net_move_pct"] = round(float((t1["R"] * (t1["stop"] - t1["entry"]).abs() / t1["entry"]).mean() * 100), 2)
    best10 = t1.groupby("symbol")["R"].sum().sort_values(ascending=False).index[:10]
    s["without_best_10_coins"] = round(float(t1[~t1["symbol"].isin(best10)]["R"].mean()), 4)
    s["sum_r"] = round(float(t1["R"].sum()), 2)
    return s


def random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    """Round 10 analyze.random_checks: any day = a random trade of the same coin from the pool; same day = a random
    trade of another coin entered the same UTC day; `beats` = share of the n draw means below the actual mean."""
    rng = np.random.default_rng(seed)
    base = base.assign(day=base["entry_time"].dt.normalize())
    coin = {k: g["R"].to_numpy() for k, g in base.groupby("symbol")}
    day = {k: g for k, g in base.groupby("day")}
    pools, apools = [], []
    for c, d in zip(sig["symbol"], sig["entry_time"].dt.normalize()):
        g = day.get(d)
        pools.append(g[g["symbol"] != c]["R"].to_numpy() if g is not None else np.array([]))
        apools.append(coin.get(c, np.array([])))
    cover, acover = sum(len(p) > 0 for p in pools), sum(len(p) > 0 for p in apools)
    anyd, same = [], []
    for _ in range(n):
        if acover:
            anyd.append(np.mean([rng.choice(p) for p in apools if len(p)]))
        if cover:
            same.append(np.mean([rng.choice(p) for p in pools if len(p)]))
    a = float(sig["R"].mean())
    f = lambda v: (round(float(np.mean(v)), 4), round(float(np.mean(np.array(v) < a)), 3)) if v else (None, None)  # noqa: E731
    return {"any_day_mean_beats": f(anyd), "any_day_covered": f"{acover}/{len(sig)}",
            "same_day_mean_beats": f(same), "same_day_covered": f"{cover}/{len(sig)}"}


def gate(s: dict, diff_t: float, total_up: bool) -> dict:
    g = {"count": bool(s.get("trades", 0) >= 100 and s.get("entry_days", 0) >= 40),
         "level": bool(s.get("trades") and s["avg_r"] >= 0.15 and (s.get("avg_r_2x") or -1) > 0),
         "pf": bool((s.get("pf") or 0) >= 1.3),
         "t_day": bool(s.get("trades") and s["t_day"] == s["t_day"] and s["t_day"] >= 2.5),
         "robust": bool(s.get("trades") and s["without_best_5_days"] > 0 and s["without_best_10_coins"] > 0),
         "paired_t": bool(diff_t == diff_t and diff_t >= 2.0),
         "total_r_year_up": bool(total_up)}
    g["pass"] = all(g.values())
    return g

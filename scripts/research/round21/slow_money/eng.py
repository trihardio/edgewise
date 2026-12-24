"""Engine of the slow account: monthly weights for many versions at once, daily value with drift, costs and financing."""
from pathlib import Path

import numpy as np
import pandas as pd

ME = Path(__file__).parent
SIDE = {"SPX": .0005, "NDX": .0005, "GLD": .0005, "ITB": .0005, "LTB": .0005, "BTC": .0012, "JKD": .0040}
LB = (3, 6, 9, 12)


def sim(W, dec, R, cash, side, costx=1., spread=.015, lag=1):
    """W (versions, decisions, assets): weights decided at the close of days[dec[k]], traded at the close `lag` days later. Drift between.
    Returns daily net returns (versions, days) and yearly one-way turnover."""
    nV, nK, nA = W.shape
    T = len(R)
    R = np.nan_to_num(R)
    out = np.zeros((nV, T), dtype=np.float32)
    held, turn = np.zeros((nV, nA)), np.zeros(nV)
    for k in range(nK):
        a = dec[k] + lag
        b = dec[k + 1] + lag if k + 1 < nK else T - 1
        if a >= T:
            break
        w = W[:, k]
        ok = ~np.isnan(w[:, 0])          # a version that skips this month lets its weights run
        t = np.where(ok[:, None], np.abs(w - held), 0)
        out[:, a] -= costx * (t @ side)
        turn += t.sum(1)
        w = np.where(ok[:, None], w, held)
        G = np.cumprod(1 + R[a + 1:b + 1], 0)
        if not len(G):
            held = w
            continue
        C = np.cumprod(1 + cash[a + 1:b + 1])
        D = np.cumprod(1 + cash[a + 1:b + 1] + spread / 252)
        c = 1 - w.sum(1)
        V = w @ G.T + np.where(c[:, None] >= 0, c[:, None] * C, c[:, None] * D)
        out[:, a + 1:b + 1] += V / np.c_[np.ones(nV), V[:, :-1]] - 1
        held = w * G[-1] / V[:, -1:]
    return out, turn / (T / 252)


def month_ends(days, start):
    p = days.to_period("M")
    i = np.flatnonzero(np.r_[p[1:] != p[:-1], False])
    return i[days[i] >= start]


def features(X, assets, dec, cash="cash", state=None):
    """At each decision day: share of rising look-backs, daily volatility and correlation, and a -1..1 value score per asset."""
    r = X[assets]
    lp = np.log1p(r.fillna(0)).cumsum().where(r.notna())
    lc = np.log1p(X[cash]).cumsum()
    ex = lp.sub(lc, axis=0)
    t = sum((ex - ex.shift(21 * m) > 0).where(ex.shift(21 * m).notna()).astype(float) for m in LB) / len(LB)
    vol = np.sqrt((r ** 2).ewm(halflife=63, min_periods=60).mean() * 252)
    vol = np.maximum(vol, .5 * np.sqrt((r ** 2).ewm(halflife=756, min_periods=120).mean() * 252))
    age = r.notna().cumsum() >= 252
    rr = r.fillna(0).to_numpy()
    S = np.eye(len(assets)) * 1e-4
    dset = {d: i for i, d in enumerate(dec)}
    a = 1 - .5 ** (1 / 126)
    Cv = np.empty((len(dec), len(assets), len(assets)))
    for d in range(len(rr)):
        S = (1 - a) * S + a * np.outer(rr[d], rr[d])
        if d in dset:
            Cv[dset[d]] = S * 252
    f = {"trend": np.nan_to_num(t.iloc[dec].to_numpy()), "vol": vol.iloc[dec].to_numpy(),
         "ok": (age.iloc[dec] & t.iloc[dec].notna()).to_numpy(), "cov": Cv, "mom": (ex - ex.shift(252)).iloc[dec].to_numpy()}
    v = np.zeros((len(dec), len(assets)))
    if state is not None:
        # the score is the place of today's value among all earlier months (from 60 months on), -1 to 1
        full = state.apply(lambda s: (s.expanding(60).rank(pct=True) * 2 - 1).fillna(0)).reindex(X.index[dec] + pd.offsets.MonthEnd(0))
        rule = {"SPX": full.ecy, "NDX": full.ecy, "ITB": (full.real10 + full.slope) / 2, "LTB": (full.real10 + full.slope) / 2, "GLD": -full.realbill}
        for i, s in enumerate(assets):
            if s in rule:
                v[:, i] = rule[s].fillna(0)
    f["value"] = v
    return f


def weights(f, assets, use, base, floor, value, freed, tvol, cap, every, capw=None):
    """One version: weights for every decision. NaN rows = nothing is traded that month."""
    ok = f["ok"] & np.isin(assets, use)
    inv = np.nan_to_num(1 / np.where(ok, f["vol"], np.nan))
    if base == "eq":
        b = np.where(ok, 1., 0.)
    elif base == "ivol":
        b = inv
    else:  # "stock": half in the stock indexes, the rest by calm
        st = np.isin(assets, ["SPX", "NDX", "JKD"])
        a, c = inv * st, inv * ~st
        b = a / np.maximum(a.sum(1, keepdims=True), 1e-9) + c / np.maximum(c.sum(1, keepdims=True), 1e-9)
    if value:
        b = b * (1 + value * f["value"])
    b = b / np.maximum(b.sum(1, keepdims=True), 1e-9)
    d = floor + (1 - floor) * f["trend"]
    w = b * d
    if freed == "share":  # money leaving a falling asset goes to the rising ones, not to bills
        w = w / np.maximum(w.sum(1, keepdims=True), 1e-9) * (d * ok).max(1, keepdims=True)
    if capw is not None:
        w = np.minimum(w, capw)
    s = w.sum(1)
    if tvol:
        pv = np.sqrt(np.einsum("ki,kij,kj->k", w, f["cov"], w)) + 1e-9
        w = w * np.minimum(tvol / pv, cap / np.maximum(s, 1e-9))[:, None]
    if every > 1:
        w = w.copy()
        w[np.arange(len(w)) % every != 0] = np.nan
    return w


def stats(r, cash=None, ann=252):
    r = np.asarray(r, float)
    e = np.cumprod(1 + r)
    dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max()
    x = r if cash is None else r - np.asarray(cash)
    return {"cagr": (e[-1] ** (ann / len(r)) - 1) * 100, "vol": r.std() * ann ** .5 * 100, "sharpe": x.mean() / x.std() * ann ** .5, "dd": dd * 100}


def basket(R):
    """Daily return of accounts held side by side from the first day."""
    e = np.cumprod(1 + R.astype(float), 1).mean(0)
    return e / np.r_[1, e[:-1]] - 1


def roll(days, Rv, bench, first=1980, top=.05, frac=.5, step=400):
    """Each January: versions whose past fall is within `frac` of the benchmark's; hold the average of the best `top` share by past growth."""
    yr = days.year.to_numpy()
    ends = np.array([np.flatnonzero(yr < y)[-1] for y in range(first, yr[-1] + 1)])
    G, F = np.empty((len(Rv), len(ends)), np.float32), np.empty((len(Rv), len(ends)), np.float32)
    for a in range(0, len(Rv), step):   # in parts: the whole table at once needs gigabytes
        L = np.cumsum(np.log1p(Rv[a:a + step].astype(float)), 1)
        G[a:a + step] = L[:, ends]
        F[a:a + step] = np.maximum.accumulate(1 - np.exp(L - np.maximum.accumulate(L, 1)), 1)[:, ends]
    be = np.cumsum(np.log1p(bench))
    bdd = np.maximum.accumulate(1 - np.exp(be - np.maximum.accumulate(be)))[ends]
    out, picks = np.full(len(days), np.nan), {}
    for j, y in enumerate(range(first, yr[-1] + 1)):
        ok = np.flatnonzero(F[:, j] <= frac * bdd[j])
        if not len(ok):
            ok = np.argsort(F[:, j])[:max(1, int(len(F) * top))]
        picks[y] = ok[np.argsort(-G[ok, j])[:max(1, int(np.ceil(len(ok) * top)))]]
        out[yr == y] = basket(np.asarray(Rv[picks[y]][:, yr == y]))
    return out, picks


def years(days, r):
    return (pd.Series(np.log1p(r), days).groupby(days.year).sum().pipe(np.expm1) * 100).round(1)

"""Shared by the venue tests: prices at 04:00 UTC, monthly members, the nine facts, and the average of the 243 follow forms in one account."""
import itertools

import numpy as np
import pandas as pd

rk = lambda z: z.rank(axis=1, pct=True) - .5


def prices(o, f, start):
    P = o[o.index.hour == 4]
    P.index = P.index.normalize()
    P = P[P.index >= start]
    fb = f.copy()
    fb.index = (fb.index - pd.Timedelta("4h")).normalize()  # funding between one 04:00 and the next
    fd = fb.groupby(level=0).sum().reindex(P.index).fillna(0)
    return P, ((P.shift(-1) / P - 1).clip(-.9, 3) - fd).fillna(0)


def members(q, P, n=100):
    mv = q.resample("MS").sum()
    mem = pd.DataFrame(False, P.index, P.columns)
    for a in mv.index:
        k = (P.index >= a + pd.DateOffset(months=1)) & (P.index < a + pd.DateOffset(months=2))
        if k.any():
            mem.loc[k, list(mv.loc[a].nlargest(n).index)] = True
    return mem & P.notna()


def frame(d, cols):
    z = pd.DataFrame({c: x[~x.index.duplicated()] for c, x in d.items() if c in cols})
    z.index = z.index.normalize().astype("datetime64[ns]")
    return np.log(z.where(z > 0)).sort_index().reindex(columns=cols)


def facts(A, sh, m):
    F = {}
    for n in (1, 3, 7):
        a, b = (rk(sh(z.rolling(n, min_periods=1).mean()).where(m)) for z in (A["ttp"] - A["ls"], A["ttp"] - A["tta"]))
        F |= {f"lean{n}": a, f"size{n}": b, f"both{n}": rk(a + b)}
    return F


def weights(z, cut, band):
    r = z.rank(axis=1, pct=True).to_numpy()
    W = np.zeros_like(r)
    L = S = np.zeros(r.shape[1], bool)
    for i in range(len(r)):
        if np.isfinite(r[i]).sum() < 15:
            L = S = np.zeros(r.shape[1], bool)
            continue
        L = (r[i] > 1 - cut) | (L & (r[i] > 1 - cut - band))
        S = (r[i] <= cut) | (S & (r[i] <= cut + band))
        W[i] = L / max(L.sum(), 1) / 2 - S / max(S.sum(), 1) / 2
    return W


def average(F, R, cost=.0015, late=0, each=False):
    out, tot, n = {}, 0, 0
    Rm = R.to_numpy()
    for k, c, b, h in itertools.product(F, (.1, .2, .3), (0, .1, .2), (1, 3, 7)):
        w = pd.DataFrame(weights(F[k], c, b)).rolling(h, min_periods=1).mean().shift(late).fillna(0).to_numpy()
        tot, n = tot + w, n + 1
        if each:
            out[f"{k}|{c}|{b}|{h}"] = pd.Series((w * Rm).sum(1) - np.abs(np.diff(w, axis=0, prepend=0)).sum(1) * cost, R.index)
    w = tot / n  # one account holds the average, so opposite trades cancel before costs
    p = pd.Series((w * Rm).sum(1) - np.abs(np.diff(w, axis=0, prepend=0)).sum(1) * cost, R.index)
    return (p, pd.DataFrame(out), w) if each else p

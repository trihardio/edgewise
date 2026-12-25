"""Minute replay of the cascade days. Prices are relative to the day's first open. Weights per crypto dollar at 1x."""
from cg import *


def day(d, kind="klines"):
    """names (columns of my grid), low, high, close as minutes x coins, relative to the first open; gaps filled with the last close"""
    z = np.load(D / f"m1/{d}_{kind}.npz"); A = z["A"].astype(float); j = np.array([IX[n] for n in z["names"]]); ok = np.isfinite(A[:, :, 3]).sum(0) > 60; A, j = A[:, ok], j[ok]
    c = pd.DataFrame(A[:, :, 3]).ffill(); o = pd.DataFrame(A[:, :, 0]).bfill().iloc[0].to_numpy(); c = c.fillna(pd.Series(o)).to_numpy() / o; lo, hi = A[:, :, 2] / o, A[:, :, 1] / o; return j, np.where(np.isfinite(lo), lo, c) - 1, np.where(np.isfinite(hi), hi, c) - 1, c - 1


def held(W, d, late=4):
    """weights in force at the cascade: the day's own"""
    return W[DAYS.get_loc(pd.Timestamp(d))]


def read(w, lo, hi, c, phi=(1., .5)):
    """A all at their worst at once | B same minute, longs at the low, shorts at the high | C minute closes | D: the exchange takes a share phi of every short away at the worst minute, the longs go on at minute lows | Lg, Sh: the long and the short leg alone, minute closes | E close of day. Loss positive."""
    p, s = np.maximum(w, 0), np.minimum(w, 0); L, S = lo @ p, hi @ s; Lc, Sc = c @ p, c @ s; o = dict(A=-(lo.min(0).clip(max=0) @ p + hi.max(0).clip(min=0) @ s), B=-(L + S).min(), C=-(Lc + Sc).min(), Lg=-Lc.min(), Sh=-Sc.min(), E=-(Lc + Sc)[-1])
    for f in phi:          # taken away at m at that minute's close: value at u >= m is L[u] + f Sc[m] + (1-f) Sc[u]
        X = (L + (1 - f) * Sc)[::-1]; o[f"D{int(100*f)}"] = max(0, -(np.minimum.accumulate(X)[::-1] + f * Sc).min())
    return o

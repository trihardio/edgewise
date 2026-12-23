"""ETF flow grid of 648 versions on a fast daily evaluator, and the half-yearly choice (used by s23 and s29)."""
import sys, numpy as np, pandas as pd
from lib import D, H, st, yr, log, ex_best
from flowlib import flows, bars, votes, book, sim4
F = flows(); o, fu = bars(); idx = o.index[o.index >= "2024-03-20"]; oo, ff = o.loc[idx], fu.loc[idx]; KS = {"all": (1 / 3, 1 / 3, 1 / 3), "btc": (1, 0, 0), "eth": (0, 1, 0), "sol": (0, 0, 1)}
r = (oo.shift(-1) / oo - 1).fillna(0).to_numpy("float32"); fn = ff.to_numpy("float32"); day = idx.normalize(); starts = np.flatnonzero(np.r_[True, day[1:] != day[:-1]]); days = day[starts]
def dayret(w, cost=.0007):                                                                                                                         # fast copy of sim4, daily sums of simple returns
    x = (w * r).sum(1) - cost * np.abs(w - np.vstack([np.zeros((1, 3), "float32"), (w * (1 + r))[:-1]])).sum(1) - (np.vstack([np.zeros((1, 3), "float32"), w[:-1]]) * fn).sum(1); return np.add.reduceat(x, starts)
def defs(f): V = votes(f); d = {k: V[k] for k in V}; d["vote"] = V.mean(axis=1).where(V.notna().all(axis=1)); return d
def grid(f, hs=(4, 8, 12)):
    W = {}
    for n, s in defs(f).items():
        for h in hs:
            for l in (16, 24, 72):
                b = book(s, idx, h, l, (1, 1, 1)).to_numpy("float32")
                for a, k in KS.items():
                    w = b * np.asarray(k, "float32")
                    for side in ("ls", "long", "short"): W[f"{n}|{a}|{h}h|{l}|{side}"] = w if side == "ls" else np.clip(w, 0, None) if side == "long" else np.clip(w, None, 0)
    return W
def chain(W, K, cost=.0007, start="2025-01-01"):
    names = list(W); R = np.stack([dayret(W[k]) for k in names], 1); w = np.zeros((len(idx), 3), "float32"); pk = []
    for s in pd.date_range(start, idx[-1], freq="6MS"): m = days < s; p = R[m]; sh = p.mean(0) / (p.std(0) + 1e-9); i = np.argsort(-sh)[:K]; q = (idx >= s) & (idx < s + pd.DateOffset(months=6)); w[q] = sum(W[names[j]][q] for j in i) / K; pk.append(names[i[0]])
    return pd.Series(dayret(w, cost), days)[start:], pk, R, names, w

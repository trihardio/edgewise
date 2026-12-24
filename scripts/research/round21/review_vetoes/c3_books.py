"""My flags and my veto on the three claimed coin books, in the round 19/20 reviewers' simulators (loaders from the lab, checked against the base returns). c3_books.py <flow|picker|lean> [draws]"""
import sys, re
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; sys.path.insert(0, str(H.parent / "vetoes")); sys.dont_write_bytecode = True
import coin_books as LB
from c1_util import *
b, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0
D, names, W, lag, f = LB.BOOKS[b](); D = pd.DatetimeIndex(D); A = "2024-01-01" if b != "lean" else "2024-01-01"
bn = [bare(str(n).split(":")[-1]) for n in names]; K = pd.read_pickle(H / "data/flags.pkl")
def put(X, shift=0):
    """day-by-coin flags of the panel -> this book's rows; row t may use flags of day t-lag."""
    Y = X.shift(shift).reindex(D - pd.Timedelta(days=lag)); o = {}
    for c in X.columns: o.setdefault(bare(c), Y[c].fillna(False).astype(bool).to_numpy())
    z = np.zeros(len(D), bool); return np.column_stack([o.get(n, z) for n in bn])
bor = lambda th, B=None: (K["B"] if B is None else B).gt(th).astype(float).rolling(3, min_periods=1).max() > 0
unl = lambda h, th, known=None: (K[f"A{h}"] > th) & (K["known"] if known is None else known)
yr = (D + pd.Timedelta(days=1 if b == "lean" else 0)).year.to_numpy()[:, None]
def picks(B=None, shift=0, au=0): 
    a = put(bor(1., B), shift) | put(unl(60, .10).shift(au).fillna(False), shift); c = put(bor(2., B), shift) | put(unl(30, .10).shift(au).fillna(False), shift); return np.where(yr == 2025, c, a)
def go(X, c=1.): return f(veto(W, X), c)[A:]
base = f(W)[A:]; print(b, "base", st(base), "last", D[-1].date(), flush=True)
P = picks(); L = {"fixed": put(bor(1.)) | put(unl(30, .05)), "borrow only": put(bor(1.)), "unlock only": put(unl(30, .05)), "claimed picks": P, "picks 1 day late": picks(shift=1), "picks 3 days late": picks(shift=3)}
for n, X in L.items():
    v = go(X); d = v - base; w = d.resample("W").sum(); print(f"  {n:18s}", st(v), "t", tt(d), "weekly t", tt(w), "by year", {int(a): round(100 * z.sum(), 1) for a, z in d.groupby(d.index.year)}, flush=True)
print("  2x base", st(f(W, 2.)[A:])["cagr"], "picks", st(go(P, 2.))["cagr"], "fixed", st(go(L["fixed"], 2.))["cagr"], flush=True)
v = go(P); v.rename("ret").rename_axis("date").to_csv(H / f"data/my_{b}_picks.csv")
# without the best five coins: lift the flag of the coins whose own ban helped most
hit = [j for j in np.flatnonzero((P & (W > 0))[D >= A].any(0))]; g = {}
for j in hit:
    X = np.zeros_like(P); X[:, j] = P[:, j]; g[j] = float((go(X) - base).sum())
o = sorted(g, key=g.get, reverse=True); X = P.copy(); X[:, o[:5]] = False
print("  coins hit", len(hit), "helped", sum(x > 0 for x in g.values()), "best", [(bn[j], round(100 * g[j], 1)) for j in o[:6]], "worst", [(bn[j], round(100 * g[j], 1)) for j in o[-3:]], "without best five", st(go(X))["cagr"], flush=True)
rng = np.random.default_rng(11); q = {"picks": [], "fixed": []}
def spells(X):
    X = X & (W > 0); o = []
    for j in np.flatnonzero(X.any(0)):
        e = np.flatnonzero(np.diff(np.r_[0, X[:, j].astype(int), 0])); o += [(a, z, j) for a, z in zip(e[::2], e[1::2])]
    return o
for nm in q:
    X0 = L["fixed"] if nm == "fixed" else P; S = spells(X0)
    for _ in range(N):
        X = np.zeros_like(P)
        for a, z, j in S:
            c = np.flatnonzero((W[a] > 0) & ~X0[a]); 
            if len(c): X[a:z, rng.choice(c)] = True
        q[nm].append(st(go(X))["cagr"])
    if N: r = st(go(X0))["cagr"]; print(f"  twins of {nm}: mean {np.mean(q[nm]):.1f} 95% {np.percentile(q[nm], 95):.1f}, list {r}, beats {100 * np.mean(np.array(q[nm]) < r):.0f}% of {N}", flush=True)

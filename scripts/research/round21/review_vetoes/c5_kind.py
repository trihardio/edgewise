"""Big Money Lean: twins of the same KIND (nearest in coin age and 30-day swing among the book's other longs that day), and the new OKX pages when fetched."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; sys.path.insert(0, str(RS / "round20/review_insider_crypto")); sys.dont_write_bytecode = True
from r2_lean import returns, days, C, O, grid
from c1_util import *
W = np.load(RS / "round20/review_insider_crypto/data/my_weights.npz")["W"].astype(float); r, f, can = returns(); ix = days + pd.Timedelta(days=1); K = pd.read_pickle(H / "data/flags.pkl")
al = lambda x: x.reindex(days).fillna(False).astype(bool).to_numpy()
hold = lambda x: x.astype(float).rolling(3, min_periods=1).max() > 0
def run(V, c=1.):
    d = np.abs(np.diff(V, axis=0, prepend=np.zeros((1, V.shape[1])))).sum(1); return pd.Series((V * (r - f)).sum(1) - .0015 * c * d, ix)["2024-01-02":"2026-12-22"]
fin = np.isfinite(O); age = pd.DataFrame(np.cumsum(fin, 0), grid).reindex(days + pd.Timedelta(hours=20)).to_numpy() / 6.   # days of history since October 2022
vol = pd.DataFrame(r).shift(1).rolling(30, min_periods=5).std().to_numpy(); rk = lambda x: pd.DataFrame(np.where(W > 0, x, np.nan)).rank(axis=1, pct=True).to_numpy()
ra, rv = rk(age), rk(vol); base = run(W); B = K["B"]
L = {"fixed": al(hold(B > 1)) | al((K["A30"] > .05) & K["known"]), "borrow": al(hold(B > 1)), "unlock": al((K["A30"] > .05) & K["known"])}
y = np.array(ix.year)[:, None]; L["picks"] = np.where(y == 2025, al(hold(B > 2)) | al((K["A30"] > .10) & K["known"]), al(hold(B > 1)) | al((K["A60"] > .10) & K["known"]))
if len(sys.argv) > 1:
    n = pd.read_parquet(H / "data/borrow_new.parquet"); n["d"] = pd.to_datetime(n.t, unit="ms").dt.floor("D"); by = {}; [by.setdefault(bare(c), c) for c in C]
    N = n.groupby(["d", "c"]).lend.mean().unstack().rename(columns=by).reindex(index=days, columns=C); print("new coin-days", int(N.notna().sum().sum()), "over 100%", int((N > 1).sum().sum()))
    L["new pages only"] = al(hold(N > 1)) & ~L["borrow"]; L["borrow old+new"] = al(hold(B.fillna(N) > 1)); L["fixed old+new"] = L["borrow old+new"] | L["unlock"]; L["picks old+new"] = np.where(y == 2025, al(hold(B.fillna(N) > 2)) | al((K["A30"] > .10) & K["known"]), L["borrow old+new"] | al((K["A60"] > .10) & K["known"]))
rng = np.random.default_rng(4)
for nm, X0 in L.items():
    v = run(veto(W, X0)); d = v - base; w = d.resample("W").sum(); print(nm, st(v), "t", tt(d), "weekly", tt(w), "2x", st(run(veto(W, X0), 2.))["cagr"], "coins", int((X0 & (W > 0))[days >= "2023-12-31"].any(0).sum()), flush=True)
    S = []; X1 = X0 & (W > 0)
    for j in np.flatnonzero(X1.any(0)): e = np.flatnonzero(np.diff(np.r_[0, X1[:, j].astype(int), 0])); S += [(a, z, j) for a, z in zip(e[::2], e[1::2])]
    q = []
    for _ in range(200):
        X = np.zeros_like(X0)
        for a, z, j in S:
            c = np.flatnonzero((W[a] > 0) & ~X0[a]); g = np.abs(ra[a, c] - ra[a, j]) + np.abs(rv[a, c] - rv[a, j]); c = c[np.argsort(np.nan_to_num(g, nan=9))[:5]]
            if len(c): X[a:z, rng.choice(c)] = True
        q.append(st(run(veto(W, X)))["cagr"])
    print(f"   same-kind twins: mean {np.mean(q):.1f} 95% {np.percentile(q, 95):.1f} beats {100 * np.mean(np.array(q) < st(v)['cagr']):.0f}% of 200", flush=True)

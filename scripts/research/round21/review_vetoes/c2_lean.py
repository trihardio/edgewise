"""Reviewer's own veto on Big Money Lean: base weights = the round 20 reviewer's saved average."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]
sys.path.insert(0, str(RS / "round20/review_insider_crypto")); sys.dont_write_bytecode = True
from r2_lean import returns, days, C, stat
W = np.load(RS / "round20/review_insider_crypto/data/my_weights.npz")["W"].astype(float)
K = pd.read_pickle(H / "data/flags.pkl"); r, f, can = returns(); ix = days + pd.Timedelta(days=1)
al = lambda x: x.reindex(days).fillna(False).astype(bool).to_numpy()
hold = lambda x, n=3: x.rolling(n, min_periods=1).max().fillna(0) > 0
bor = lambda th: al(hold((K["B"] > th).astype(float)))
unl = lambda h, th: al((K[f"A{h}"] > th) & K["known"])
def veto(W, X, refill=True, cap=2.):
    L = W.clip(0); s = W - L; keep = np.where(X, 0, L); free = L.sum(1) - keep.sum(1); k = keep.sum(1)
    g = np.minimum(1 + np.divide(free, k, out=np.zeros_like(k), where=k > 0), cap) if refill else 1.
    return keep * np.reshape(g, (-1, 1)) + s if refill else keep + s
def run(V, cost=.0015):
    d = np.abs(np.diff(V, axis=0, prepend=np.zeros((1, V.shape[1])))).sum(1)
    x = pd.Series((V * (r - f)).sum(1) - cost * d, ix); return x["2024-01-02":"2026-12-22"]
def tt(d): return round(float(d.mean() / d.std() * len(d) ** .5), 2)
if __name__ == "__main__":
    b = run(W); print("base", stat(b))
    F = {"fixed b100+u5/30": bor(1.) | unl(30, .05), "borrow only": bor(1.), "unlock only": unl(30, .05), "b100+u10/60": bor(1.) | unl(60, .10), "b200+u10/30": bor(2.) | unl(30, .10), "b85 (rate/0.85)": bor(.85) | unl(30, .05)}
    y = np.array(ix.year)[:, None]; F["claimed yearly picks"] = np.where(y == 2025, F["b200+u10/30"], F["b100+u10/60"])
    for n, X in F.items():
        v = run(veto(W, X)); q = stat(v); d = v - b
        print(n, q, "diff t", tt(d), {int(a): round(100 * float(z.sum()), 1) for a, z in d.groupby(d.index.year)}, "2x", stat(run(veto(W, X), .003))["cagr"], "cash", stat(run(veto(W, X, False)))["cagr"], "coins", int((X & (W > 0))[days >= "2024-01-01"].any(0).sum()))
    print("2x base", stat(run(W, .003))["cagr"])

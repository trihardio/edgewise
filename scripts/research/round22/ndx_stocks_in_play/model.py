"""Walk-forward additive model: each year fitted on all earlier years only, predicts SPY-hedged open-to-close (bps) from facts known at the 09:30 print.
Quantile bins (edges from the first training years) -> ridge. Writes data/pred.parquet (sym, d, pr, oc ...)."""
import numpy as np, pandas as pd, sys
from pathlib import Path
import pyarrow.parquet as pq
D = Path(__file__).resolve().parent / "data"
F = ["xg", "ga", "atr", "adv", "raw", "r5", "r20", "prv", "pday", "pret", "hh", "sgap", "io20", "on20", "io60", "on60", "io250", "on250", "clv"]
Q = [.01, .03, .1, .2, .35, .5, .65, .8, .9, .97, .99, .997]
MODE = sys.argv[1] if len(sys.argv) > 1 else "open"  # "close" = only facts of the evening before: no gap, so an order for the opening auction can use it
if MODE == "close": F = [f for f in F if f not in ("xg", "ga", "sgap")]
def load(y):
    x = pd.read_parquet(D / "panel.parquet", filters=[("d", ">=", pd.Timestamp(y, 1, 1)), ("d", "<=", pd.Timestamp(y, 12, 31))])
    x["xg"] = x.gap - x.sgap; x["ga"] = x.xg / x.atr; x["oc"] = x.c / x.o - 1 - x.sday
    return x[(x.raw >= 5) & (x.oc.abs() < 1) & (x.gap.abs() < 3) & (x.n > 60)].reset_index(drop=True)
def design(x, E):
    n = len(x); cols = []; off = 0; k = len(Q) + 2  # bin 0 = missing
    B = {}
    for f in F:
        v = x[f].values.astype("float64"); b = np.searchsorted(E[f], v) + 1; b[~np.isfinite(v)] = 0; B[f] = b
    c5 = lambda f, cuts: np.searchsorted(cuts, B[f])
    if MODE == "close":
        pv = c5("prv", [6, 10, 11, 12, 13]); pd5 = c5("pday", [3, 5, 9, 11, 12]); pr5 = c5("pret", [3, 5, 9, 11, 12]); r = c5("r5", [3, 5, 9, 11, 12]); at = c5("atr", [5, 8, 10, 12])
        X = [(B[f], k) for f in F] + [(pv * 6 + pd5, 36), (pv * 6 + pr5, 36), (pr5 * 6 + r, 36), (pv * 5 + at, 30), (r * 5 + at, 30)]
        return stack(X, n)
    news = np.where(x.er.values, 2, np.where(x.k8.values > 0, 1, 0)); g = c5("xg", [2, 3, 4, 10, 11, 12, 13]); pv = c5("prv", [6, 10, 11, 12, 13]); pd5 = c5("pday", [3, 5, 9, 11, 12]); r = c5("r5", [3, 5, 9, 11, 12]); at = c5("atr", [5, 8, 10, 12]); sg = c5("sgap", [3, 5, 9, 11])
    X = [(B[f], k) for f in F] + [(news * 8 + g, 24), (pv * 6 + pd5, 36), (g * 6 + pd5, 48), (g * 6 + r, 48), (g * 5 + at, 40), (g * 5 + sg, 40), (sg * 5 + at, 25), (pv * 8 + g, 48)]
    return stack(X, n)
def stack(X, n):
    idx = np.empty((n, len(X)), np.int32); off = 0
    for i, (b, m) in enumerate(X): idx[:, i] = off + b; off += m
    return idx, off
def gram(idx, p, y, w):
    A = np.zeros((p, p)); b = np.zeros(p); K = idx.shape[1]
    for i in range(K):
        b += np.bincount(idx[:, i], w * y, p)
        for j in range(i, K):
            m = np.bincount(idx[:, i].astype(np.int64) * p + idx[:, j], w, p * p).reshape(p, p); A += m if i == j else m + m.T
    return A, b
if __name__ == "__main__":
    e = pd.concat([load(y)[F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], Q)) for f in F}; del e
    A = B0 = None; out = []; cf = {}
    for y in range(2010, 2027):
        x = load(y); idx, p = design(x, E); yv = np.clip(x.oc.values, -.2, .2) * 1e4; w = 1 / np.clip(x.atr.values, .01, .2) ** 2 * 1e-3
        if y >= 2013:
            be = np.linalg.solve(A + np.eye(p) * lam, B0); x["pr"] = be[idx].sum(1).astype("float32"); cf[y] = be
            out.append(x[["sym", "d", "pr", "oc", "o", "h", "l", "c", "pc", "no", "xg", "ga", "atr", "adv", "raw", "prv", "pret", "pday", "r5", "er", "k8", "sgap", "sday", "rv"]])
        a, b = gram(idx, p, yv, w); A = a if A is None else A + a; B0 = b if B0 is None else B0 + b; lam = 200 * w.mean() ; print(y, len(x), flush=True)
    o = pd.concat(out); o.to_parquet(D / f"pred_{MODE}.parquet")
    o["y"] = o.d.dt.year; T = []
    for a in (1e7, 5e7, 1e8, 3e8, 1e9):
        u = o[o.adv >= a]; rk = u.groupby("d").pr.rank(ascending=False, method="first"); n = u.groupby("d").pr.transform("size"); R = {}
        for nm, q in [("L5", rk <= 5), ("L20", rk <= 20), ("S20", rk > n - 20), ("S5", rk > n - 5)]:
            v = u[q]; g = v.groupby("d").oc.mean(); R[f"{nm}|{a:.0e}"] = {**(g.groupby(g.index.year).mean() * 1e4).round(0).to_dict(), "all": round(g.mean() * 1e4, 1), "t": round(g.mean() / g.std() * len(g) ** .5, 1), "pr": round(v.pr.mean())}
        T.append(pd.DataFrame(R))
    t = pd.concat(T, axis=1); t.to_csv(D / f"model_{MODE}.csv")

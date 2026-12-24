"""Two checks of the 09:28 order cut-off on daily bars: `pun` = model2 fed with a gap that misses the real one by a random 0.11 ATR (the measured size of the move 09:27 to the open), `puc` = model without any gap. -> data/pred3.parquet"""
import numpy as np, pandas as pd
import model2 as M
from model import gram, stack
D = M.D; G0 = {"xg", "ga", "sgap", "mg", "hg"}; FC = [f for f in M.F if f not in G0]; k = M.k; rng = np.random.default_rng(7)
def dc(x, E):
    B = {}
    for f in FC: v = x[f].values.astype("float64"); b = np.searchsorted(E[f], v) + 1; b[~np.isfinite(v)] = 0; B[f] = b
    c5 = lambda f, c: np.searchsorted(c, B[f]); C6 = [3, 5, 9, 11, 12]; pv, pd5, p1, r, at, io = c5("prv", [6, 10, 11, 12, 13]), c5("pday", C6), c5("pret", C6), c5("r5", C6), c5("atr", [5, 8, 10, 12]), c5("io60", [3, 5, 9, 11])
    return stack([(B[f], k) for f in FC] + [(x.d.dt.day_of_week.values, 5), (x.erl.values.astype(int), 4), (pv * 6 + pd5, 36), (pv * 6 + p1, 36), (p1 * 6 + r, 36), (pv * 5 + at, 30), (r * 5 + at, 30), (at * 5 + io, 25), (p1 * 5 + at, 30)], len(x))
e = pd.concat([M.load(y)[M.F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], M.Q)) for f in M.F}; del e; S = [None] * 4; out = []
for y in range(2010, 2027):
    x = M.load(y); u = np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3); w = np.ones(len(x)); idx, p = M.design(x, E); jdx, q = dc(x, E)
    if y >= 2013:
        b = np.linalg.solve(S[0] + np.eye(p) * 300, S[1]); c = np.linalg.solve(S[2] + np.eye(q) * 300, S[3]); n = x.copy(); n["xg"] = x.xg - rng.normal(0, 1, len(x)) * .11 * x.atr; n["ga"] = n.xg / n.atr; ndx, _ = M.design(n, E)
        x["pu"], x["pun"], x["puc"] = b[idx].sum(1).astype("float32"), b[ndx].sum(1).astype("float32"), c[jdx].sum(1).astype("float32"); out.append(x[["sym", "d", "pu", "pun", "puc", "oc", "atr", "adv", "raw", "plow", "sday"]])
    R = [*gram(idx, p, u, w), *gram(jdx, q, u, w)]; S = R if S[0] is None else [a + b for a, b in zip(S, R)]; print(y, flush=True)
o = pd.concat(out); o.to_parquet(D / "pred3.parquet"); a = o[o.adv >= 1e8]; s = a[~(a.plow <= -.10)]
for m in ("pu", "pun", "puc"):
    for kk in (5, 10):
        S_ = -s[s.groupby("d")[m].rank(method="first") <= kk].groupby("d").oc.mean(); L = a[a.groupby("d")[m].rank(method="first", ascending=False) <= kk].groupby("d").oc.mean(); f = lambda z: f"{z.mean() * 1e4:5.1f} bps SR {z.mean() / z.std() * 252 ** .5:4.2f} yrs " + " ".join(f"{v * 1e4:.0f}" for v in z.groupby(z.index.year).mean())
        print(m, kk, "short", f(S_)); print(m, kk, "long ", f(L)); print(m, kk, "both ", f(S_ + L))

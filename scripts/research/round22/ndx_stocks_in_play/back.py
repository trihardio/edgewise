"""Fresh years: the additive model fitted on 2014-2026 only and used on 2010-2012, years that only ever served as training data. Bins come from 2014-2016. Same book, same costs."""
import numpy as np, pandas as pd
import model2 as M
from model import gram
from book2 import sr, line
import book4 as B
e = pd.concat([M.load(y)[M.F] for y in (2014, 2015, 2016)]); E = {f: np.unique(np.nanquantile(e[f], M.Q)) for f in M.F}; del e; S = None; rng = np.random.default_rng(7)
for y in range(2014, 2027):
    x = M.load(y); idx, p = M.design(x, E); A, b = gram(idx, p, np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3), np.ones(len(x))); S = [A, b] if S is None else [S[0] + A, S[1] + b]
be = np.linalg.solve(S[0] + np.eye(p) * 300, S[1]); out = []
for y in (2010, 2011, 2012):
    x = M.load(y); x = x[x.adv >= 5e7].reset_index(drop=True); n = x.copy(); n["xg"] = x.xg - rng.normal(0, 1, len(x)) * .19 * x.atr; n["ga"] = n.xg / n.atr; x["mix"] = be[M.design(n, E)[0]].sum(1); x["ga"] = -x.xg / x.atr; out.append(x)
a = pd.concat(out).reset_index(drop=True); a = a[a.oc.abs() < .8]; a["nq"] = a.sym.isin(B.Q)
for nm, u in (("all US $50m+", a), ("all US $100m+", a[a.adv >= 1e8]), ("Nasdaq $50m+", a[a.nq])):
    for m, k in (("mix", 5), ("mix", 10), ("ga", 5)): line(B.book(u, m, k), f"{nm} {m} {k}+{k}")

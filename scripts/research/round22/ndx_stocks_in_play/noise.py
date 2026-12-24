"""How wrong may the 09:27 gap be? Additive model fed with gaps off by a random 0.1 to 0.5 ATR: result of 5+5, and how many of its picks lie outside the 20 best by the real gap (names the re-rank test cannot see)."""
import numpy as np, pandas as pd
import model2 as M
from model import gram
rng = np.random.default_rng(11); e = pd.concat([M.load(y)[M.F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], M.Q)) for f in M.F}; del e; S = None; out = []; LV = (0, .1, .2, .3, .5)
for y in range(2010, 2027):
    x = M.load(y); idx, p = M.design(x, E); u = np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3); hi = (x.adv >= 5e7).values
    if y >= 2013:
        b = np.linalg.solve(S[0] + np.eye(p) * 300, S[1]); v = x[hi].reset_index(drop=True)
        for q in LV: n = v.copy(); n["xg"] = v.xg - rng.normal(0, 1, len(v)) * q * v.atr; n["ga"] = n.xg / n.atr; v[f"p{q}"] = b[M.design(n, E)[0]].sum(1).astype("float32")
        out.append(v[["sym", "d", "adv", "plow", "gap", "oc"] + [f"p{q}" for q in LV]])
    A, B = gram(idx, p, u, np.ones(len(x))); S = [A, B] if S is None else [S[0] + A, S[1] + B]
o = pd.concat(out).reset_index(drop=True); o = o[o.oc.abs() < .8]; Q = set(pd.read_csv(M.D / "nasdaqlisted.txt", sep="|").Symbol.dropna())
for nm, u in (("all $100m", o[o.adv >= 1e8]), ("ndx $50m", o[o.sym.isin(Q)])):
    s = u[~(u.plow <= -.10) & (u.gap > -.08)]; r0, l0 = s.groupby("d")["p0"].rank(method="first"), u.groupby("d")["p0"].rank(method="first", ascending=False)
    for q in LV: a, b = s.groupby("d")[f"p{q}"].rank(method="first") <= 5, u.groupby("d")[f"p{q}"].rank(method="first", ascending=False) <= 5; z = -s[a].groupby("d").oc.mean() + u[b].groupby("d").oc.mean(); print(f"{nm} gap off by {q} ATR: {z.mean() * 1e4:5.1f} bps gross, Sharpe {z.mean() / z.std() * 252 ** .5:4.2f}, outside the real top 20: short {(r0[a] > 20).mean():.0%} long {(l0[b] > 20).mean():.0%}")

"""Lab simulator against mine on one rule: panels, signals, trades. Then lab simulator with stricter fills."""
import sys; sys.dont_write_bytecode = True
import pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).parent; sys.path.insert(0, str(D)); import mysim as m
sys.path.insert(0, str(D.parent / "idx52w")); from cache import *
P, F, _ = fast(); idx = P["idx"]; cols = [c[4:] for c in F["cols"]]
jj = np.array([list(m.names).index(c) if c in set(m.names) else -1 for c in cols]); a, b = idx.searchsorted(pd.Timestamp("2010-12-30")), len(idx)
al = lambda x: pd.DataFrame(np.asarray(x, float), m.days).reindex(idx).to_numpy()[:, jj]
br = F["br"] > .4; C = P["Cf"]; r5 = np.vstack([np.zeros((5, C.shape[1])), C[5:] / C[:-5] - 1])
s = (F["ma50"] > F["ma200"]) & (C > F["ma50"]) & F["U"] & (F["hi"] >= .95) & (F["rsm"] >= .9) & (r5 < .2) & br[:, None]
mine = m.uni & (m.prk >= .9) & (m.s50 > m.s200) & (m.C > m.s50) & (m.C >= .95 * m.hc250) & (m.r5 < .2) & (m.breadth > .4)[:, None]
M = np.nan_to_num(al(mine)).astype(bool); yr = idx.year
for y in range(2011, 2027):
    k = yr == y; print(y, "signals lab/mine/both", int(s[k].sum()), int(M[k].sum()), int((s & M)[k].sum()), "| universe", int(F["U"][k].sum()), int(np.nan_to_num(al(m.uni))[k].sum()), "| gate open", round(br[k].mean(), 2), round(np.nan_to_num(al(np.repeat((m.breadth > .4)[:, None], m.ns, 1)))[k, 0].mean(), 2))
kw = dict(key=F["rsm"], N=10, eq_w=True, wmax=.1, T=None, entry="open", gate=br, st=5., tm=2.5)
def go(nm, P=P, s=s, **k):
    e, T = sim(P, F, s, a, b, **{**kw, **k}); r = e.pct_change().fillna(0)["2011":]; print(nm, *[round(float(x), 2) for x in met(r)], len(T), *years(r).values(), flush=True); return r, T
r0, T0 = go("lab"); go("lab 5+pyr", N=5, wmax=.4, pyr=1.)
tr = []; mr = m.run(trades=tr); print("daily correlation", round(r0.corr(mr), 3))
O, V = P["O"], al(m.VW * 1.0); scale = P["Cf"] / al(m.C); V = V * scale; ok = np.isfinite(V) & np.isfinite(O)
S = al(np.vstack([np.zeros((m.n0, m.ns)), m.src[m.n0:]])); no = (S == 3) & np.isfinite(O); print("days with no known open, share of tradable 2020 on", round((no & F["U"])[idx.year >= 2020].sum() / F["U"][idx.year >= 2020].sum(), 4))
g = (O / V - 1)[no & F["U"]]; print("lab's stand-in open against the day's average price: median", round(float(np.nanmedian(g)) * 100, 2), "%, mean", round(float(np.nanmean(g)) * 100, 2), "%")
P1 = {**P, "O": np.where(no & ok, V, O)}; go("average price where the open is unknown", P1); go("  5+pyr", P1, N=5, wmax=.4, pyr=1.)
P2 = {**P, "O": np.where(ok, V, O)}; go("average price for every fill from 2020", P2); go("  5+pyr", P2, N=5, wmax=.4, pyr=1.)
strict = P["nosell"].copy(); Cp = np.vstack([P["Cf"][:1], P["Cf"][:-1]]); q = Cp / (P["Cf"] / P["R"]); dd = m.DI if len(m.DI) == len(idx) else (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy()
lim = np.array([[1 - m.arb(d, x) if np.isfinite(x) else 0 for x in row] for d, row in zip(dd[a:], q[a:])]); strict[a:] |= O[a:] <= Cp[a:] * lim * 1.002
P3 = {**P, "nosell": strict}; go("no sale when the open is at the lower limit", P3); go("  5+pyr", P3, N=5, wmax=.4, pyr=1.)

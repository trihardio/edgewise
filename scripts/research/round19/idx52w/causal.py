"""No lookahead: rebuild every input on data cut at a date and compare the decision row and the trades before it with the full run."""
from sim import *
import gc
m = pd.read_pickle(ME / "data/panel.pkl"); raw = {k: m[k] for k in "OHLCRVDX"}; full = {}; DATES = ["2009-08-14", "2016-09-01", "2021-03-10", "2023-11-15", "2025-08-22", "2026-10-02"]
def sig(P, F):
    C = P["Cf"]; r5 = np.vstack([np.zeros((5, C.shape[1])), C[5:] / C[:-5] - 1]); g = F["br"] > .4
    return (F["ma50"] > F["ma200"]) & (C > F["ma50"]) & F["U"] & (F["hi"] >= .95) & (F["rsm"] >= .9) & (r5 < .2) & g[:, None], g
def run(P, F, a, b): s, g = sig(P, F); return s, sim(P, F, s, a, b, key=F["rsm"], N=10, eq_w=True, wmax=.1, T=None, entry="open", gate=g, st=5., tm=3.)[0]
P, F, S = setup19(); idx = P["idx"]; a = idx.searchsorted(pd.Timestamp("2006-01-01")); s, e = run(P, F, a, len(idx)); s = s.copy(); keep = {k: F[k][[idx.searchsorted(pd.Timestamp(d), side="right") - 1 for d in DATES]] for k in ("rsm", "h22", "a22", "a14", "ma100")}; del P, F, S; gc.collect(); bad = 0
for n, d in enumerate(DATES):
    t = idx.searchsorted(pd.Timestamp(d), side="right"); pd.to_pickle({k: raw[k].iloc[:t] for k in raw}, ME / "data/cut.pkl"); P, F, S = setup19("cut.pkl"); s2, e2 = run(P, F, a, t); k1 = int((s2[-1] != s[t - 1]).sum()); k2 = sum(int((~np.isclose(F[k][-1], keep[k][n], rtol=1e-5, equal_nan=True)).sum()) for k in keep); k3 = float(abs(e2.iloc[:-1] / e.iloc[:len(e2) - 1] - 1).max()); bad += k1 + k2; print(d, "signals", int(s2[-1].sum()), "signal mismatches", k1, "input mismatches", k2, "largest equity gap before the cut", round(k3, 8)); del P, F, S; gc.collect()
print("total mismatches", bad)

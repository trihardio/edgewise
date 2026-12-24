"""Collects every version tried into trials.csv (step, version, Sharpe by era)."""
from final import *
o = []
def add(step, names, S): o.append(pd.DataFrame({"step": step, "version": names, "sharpe_a": S[0], "sharpe_b": S[1], "sharpe_c": S[2]}))
g = pd.read_csv(H / "data/trials_gates.csv"); add("gates: hedged Cboe option index, on/off (91-05, 06-18, 19-26)", g.version, (g["91-05"], g["06-18"], g["19-26"]))
l = pd.read_csv(H / "data/trials_ladder.csv"); add("ladder: the same sold as a 21-day ladder", l[["what", "corr", "kind", "a", "b", "term"]].astype(str).agg(" ".join, axis=1), (l.sh91_05, l.sh06_18, l.sh19_26))
c = pd.read_csv(H / "data/trials_cells.csv"); add("cells: learner (all, to 2018, 2019 on)", c[["what", "corr", "bins", "term"]].astype(str).agg(" ".join, axis=1), (c.sh, c.sh_to18, c.sh_19))
v = pd.read_csv(H / "data/trials_vxbox.csv"); q = v.columns[:7]; add("vxbox: short or long VIX futures (06-12, 13-18, 19-26)", v[q].astype(str).agg(" ".join, axis=1), (v.a, v.b, v.c))
k = pd.read_csv(H / "data/trials_calm.csv"); q = k.columns[:5]; add("calm: narrow family", k[q].astype(str).agg(" ".join, axis=1), tuple(k[x] for x in k.columns[5:8]))
RC.update({(n, w): rk(x, w) for n, x in (("RV21", P.rv21), ("RV63", (P.spx ** 2).rolling(63).mean())) for w in WIN}); RC.update({("mean6", w): (sum(RC[(m, w)] for m in C) + RC[("RV21", w)] + RC[("RV63", w)]) / 6 for w in WIN})
cols, _, X, ix = versions(C + ("mean4", "RV21", "RV63", "mean6")); e = []
for a, b in (("2006-09", "2012"), ("2013", "2018"), ("2019", "2026")): s = ix.slice_indexer(a, b); e.append(X[:, s].mean(1) / np.maximum(X[:, s].std(1), 1e-9) * 252 ** .5)
add("final: free choice, futures at 0.3x (window, key, VIX side, limit, corr side, limit, direction)", [str(x) for x in cols], e)
extra = ["exact.py: 13 signals x 3 indexes by quarter, 4 indexes by corner"] * 43 + ["tail.py: 4 VIXM and 2 S&P hedges"] * 6 + ["variants.py: curve floor 3, volatility sizing 1"] * 4 + ["spy_gate.py: 9 structures x 3 terms on real quotes"] * 27 + ["final.py: share kept, 5 values; sizes 4; VIX key alone 20"] * 29 + ["wide.py: other second keys"] * 20 + ["look1.py: 7 state tables x 11 instruments"] * 77 + ["check.py: 24 refit-month books, strict and backfilled"] * 24 + ["check.py: VIX key alone, free choice of 80"] * 80 + ["claim.py: 12 refit months averaged, S&P mixes 3"] * 4 + ["keys_luck.py: VIX key alone, best 2, 8, 16 of 80"] * 3 + ["calm.py: sector returns with dividends"]
o.append(pd.DataFrame({"step": "looks and checks", "version": extra})); T = pd.concat(o); T.round(3).to_csv(H / "trials.csv", index=False); print(len(T), T.groupby("step", sort=False).size().to_string())

import os, itertools, pickle
from rv import *
os.makedirs(S, exist_ok=True)
un = {}; ret = {}; tot = 0
dayw = {}
for top in (40, 80, 150):
    g = groups(uni(top))
    for s, st in enumerate(SETS):
        sc = sum(g[k].fillna(0) for k in st).where(g[st[0]].notna())
        for q in QS: dayw[top, s, q] = day(sc, q).astype("float32")
for s, (u, tops), q, (h, hs) in itertools.product(range(7), UN.items(), QS, HS.items()):
    w = sum(dayw[t, s, q] for t in tops) / len(tops)
    w = sum(w.rolling(n, min_periods=1).mean() for n in hs) / len(hs)
    k = f"{s}{u}{q}{h}"; np.save(S + k + ".npy", w.to_numpy("float32")); tot = tot + w
    ret[k] = simulate(w).ret
pd.DataFrame(ret).to_parquet("data/cells.parquet")
tot = tot / len(ret); T = trend(); np.save(S + "avg.npy", tot.to_numpy("float32")); T.to_parquet("data/trend.parquet")
res = {}
for nm, w in (("flow", tot), ("trend", T), ("flow+trend", tot + T), ("flow+vt", voltarget(tot)[0]), ("both", voltarget(tot + T)[0])):
    f = simulate(w, band=.002 if nm in ("flow+vt", "both") else 0); f.to_parquet(f"data/fixed_{nm}.parquet"); x = f.loc["2022":]
    print(nm, stats(x.ret), "gross", round(x.gross.mean(), 2), "fund/yr", round(36500 * x.fund.mean(), 1), "cost/yr", round(36500 * x.cost.mean(), 1), flush=True)

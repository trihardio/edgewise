"""Half-spread of each event stock from its own highs, lows and closes in the 60 sessions before (Abdi and Ranaldo 2017) -> hs column in data/fe.parquet"""
from lib import *
f = pd.read_parquet(D / "fe.parquet").drop(columns=["hs"], errors="ignore"); YS = np.load(D / "meta.npz")["YS"]; f["hs"] = np.nan; use = f.groupby("j").groups; c = duckdb.connect(); c.execute("set threads=2; set memory_limit='800MB'"); c.register("w", pd.DataFrame({"sym": sorted({str(YS[j]) for j in use if YS[j]})}))
y = c.execute(f"select sym,d,h,l,c from '{D}/yh.parquet' join w using(sym) where d>='2010-01-01' and h>0 and l>0 order by sym,d").df(); y["i"] = np.searchsorted(days, y.d.values.astype("datetime64[D]")); y["lc"], y["et"] = np.log(y.c), (np.log(y.h) + np.log(y.l)) / 2; G = {k: (v.i.values, v.lc.values, v.et.values) for k, v in y.groupby("sym")}; hs = f.hs.values.copy()
for j, ix in use.items():
    g = G.get(str(YS[j]))
    if g is None: continue
    i, lc, e = g; x = np.r_[(lc[:-1] - e[:-1]) * (lc[:-1] - e[1:]), np.nan]
    for n in ix: b = np.searchsorted(i, f.k.values[n]) - 1; v = x[max(0, b - 60):b]; hs[n] = np.sqrt(max(4 * np.nanmean(v), 0)) / 2 if len(v) > 20 else np.nan
f["hs"] = hs; f.to_parquet(D / "fe.parquet"); q = f[(f.p >= 2) & (f.dv20 > 2e5) & (f.val30 > 5e4)]
for nm, m in {"<100m": q.mc < 1e8, "100-300m": q.mc.between(1e8, 3e8), "300m-1b": q.mc.between(3e8, 1e9), ">1b": q.mc > 1e9}.items(): print(nm, int(m.sum()), "half-spread % mean", round(100 * q.hs[m].mean(), 2), "median", round(100 * q.hs[m].median(), 2))

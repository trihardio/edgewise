"""Second layer on evt.npz: when the earnings release came and how the price took it (8-K item 2.02), other 8-Ks, insider buying, 10-session and 42-session windows, open fill, spread to charge. -> data/evt2.npz"""
from evm import *
c = duckdb.connect(); k8 = c.execute(f"select j,k,items from '{ME.parent}/us_text/data/k8.parquet' where k>0 and not am order by j,k").df(); n = len(a); G = {}
def asof(sub):
    """index of the last 8-K of this kind that was public on the evening of session a (k = first session that opens after it: k <= a+1)"""
    s = sub.sort_values(["j", "k"]); key = s.j.values * 10000 + s.k.values; i = np.searchsorted(key, j * 10000 + a + 1, side="right") - 1; i0 = np.maximum(i, 0); return np.where((i >= 0) & (s.j.values[i0] == j), s.k.values[i0], -9999), key
kk, key = asof(k8[k8["items"].str.contains("2.02", regex=False)]); age = a + 1 - kk; ok = age <= 120; G["g_age"] = np.where(ok, age, np.nan); Js = np.unique(j); pos = {q: x for x, q in enumerate(Js)}; ci = np.array([pos[q] for q in j]); C = np.zeros((T + 1, len(Js)), "f4"); src = arr("R")
for x, q in enumerate(Js): C[1:, x] = np.cumsum(np.log1p(np.maximum(np.nan_to_num(np.array(src[:, q], "f8")), -.99)))
IW = np.r_[0, np.cumsum(np.log1p(etf("IWM")))]; lr = lambda x, y: (C[y + 1, ci] - C[np.maximum(x, 0) + 1, ci]) - (IW[y + 1] - IW[np.maximum(x, 0) + 1])
rx = lr(kk - 1, np.minimum(np.maximum(kk, 0), a)); G["g_rx"] = np.where(ok & (kk <= a), rx, np.nan); G["g_since"] = np.where(ok & (kk < a), lr(np.minimum(kk, a), a), np.nan)
allk = np.sort(k8.j.values * 10000 + k8.k.values); G["g_n8k"] = np.searchsorted(allk, j * 10000 + a + 1, side="right") - np.searchsorted(allk, j * 10000 + a - 62)
for it in ("3.02", "5.02", "1.01", "8.01", "7.01"): _, ky = asof(k8[k8["items"].str.contains(it, regex=False)]); G["g_" + it] = np.searchsorted(ky, j * 10000 + a + 1, side="right") - np.searchsorted(ky, j * 10000 + a - 62)
b_ = c.execute(f"select cik, kd::date d, sum(val) v, count(distinct ins) n from '{O19}/buys.parquet' where kd>='2010-06-01' and val between 1000 and 5e7 and not ten group by 1,2").df(); b_["j"] = b_.cik.map({q: x for x, q in enumerate(ciks)}); b_ = b_.dropna(subset=["j"]); b_["k"] = np.searchsorted(days, b_.d.values.astype("datetime64[D]")) + 1; b_ = b_.sort_values(["j", "k"]); ky = (b_.j.values * 10000 + b_.k.values).astype("i8"); cv, cn = np.r_[0, np.cumsum(b_.v.values)], np.r_[0, np.cumsum(b_.n.values)]
i1, i0 = np.searchsorted(ky, j * 10000 + a, side="right"), np.searchsorted(ky, j * 10000 + a - 62); G["i_val"] = (cv[i1] - cv[i0]) / mc; G["i_n"] = cn[i1] - cn[i0]          # a Form 4 counts from the session after its filing day
o = {}; lastc = np.minimum(LAST[j] + 1, T - 1)
for H in (10, 42):
    e0 = a + 1; e1 = np.minimum(np.minimum(e0 + H, T - 1), np.maximum(lastc, e0)); dead = (END[j] == 2) & (LAST[j] < T - 1) & (LAST[j] + 1 <= e1); o[f"y{H}"] = np.where(e0 + H <= T - 1, np.exp(C[e1 + 1, ci] - C[e0 + 1, ci]) * np.where(dead, .5, 1) - np.exp(IW[e1 + 1] - IW[e0 + 1]), np.nan).astype("f4")
g = np.clip(((np.log10(mc) - 7.5) * 4).astype(int), 0, 14); hsc = hs.copy(); s = np.argsort(a, kind="stable")
for q in range(15):
    i = s[g[s] == q]
    if len(i) > 50: med = pd.Series(hs[i]).rolling(400, min_periods=20).median().shift(1).bfill().values; hsc[i] = np.maximum(hs[i], med)
O = arr("O"); op = np.array([O[x + 1, q] if x + 1 < T else np.nan for x, q in zip(a, j)], "f4"); X2 = np.c_[X, np.stack([np.asarray(v, "f4") for v in G.values()], 1)]; nm2 = np.r_[nm, np.array(list(G))]
np.savez(D / "evt2.npz", X=X2, names=nm2, j=j, a=a, mc=mc, px=px, dv=dv, hs=hs, hsc=hsc, op=op, **o, **{k: e[k] for k in ("y5", "y21", "y63")})
print(X2.shape, {k: round(float(np.isfinite(np.asarray(v, "f8")).mean()), 2) for k, v in G.items()}, "age quantiles", np.nanquantile(G["g_age"], [.1, .25, .5, .75, .9]), "insider buys in", round(float((G["i_n"] > 0).mean()), 3), "op", np.nanquantile(op, [.01, .5, .99]).round(3))
m = (mc >= 5e7) & (mc < 3e8); print("spread charged a side, $50-300m: measured median", np.median(hs[m]).round(4), "charged median", np.median(hsc[m]).round(4), "mean", hsc[m].mean().round(4)); print({k: round(float(np.nanmean(v)) * 100, 2) for k, v in o.items()})

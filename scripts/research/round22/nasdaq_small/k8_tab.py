"""Every session on which a company of $40m to $1bn made an 8-K public. Decision at that session's close, fill at the next open (or next printed close). -> data/k8_tab.parquet (prices, facts, returns) and data/k8_x.npz (features without phrases)"""
from lib22 import *; np.seterr(all="ignore")
K8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "an", "items", "et", "ni", "am"]); K8 = K8[(K8.k > 700) & (K8.k < T - 1)]; ITS = ["1.01", "1.02", "2.01", "2.02", "2.03", "2.05", "2.06", "3.01", "3.02", "3.03", "4.01", "4.02", "5.01", "5.02", "5.03", "5.07", "7.01", "8.01"]
it = K8["items"].fillna("")
for i in ITS: K8["i" + i] = it.str.contains(i, regex=False).astype("i1")
K8["pre"] = ((K8.et.dt.hour * 60 + K8.et.dt.minute) < 565).astype("i1"); K8["am"] = K8.am.astype("i1"); q = K8.drop(columns=["an", "items", "et"]).groupby(["j", "k"], sort=True).max().reset_index()
IW = np.r_[0, np.cumsum(np.log1p(B["IWM"]))]; H = (5, 10, 21, 42, 63); out = []
for j, v in q.groupby("j"):
    v = v[v.k + 1 <= LAST[j]]; k = v.k.values
    if not len(k): continue
    m = np.array(MC[:, j]); u = (m[k - 1] >= 4e7) & (m[k - 1] < 1e9); k, v = k[u], v[u]
    if not len(k): continue
    p = np.array(P[:, j], "f8"); pf = pd.Series(p).ffill(limit=10).values; c = np.array(clong(j), "f8"); cs = np.array(CS[:, j], "f8"); r = np.array(R[:, j], "f8"); o = np.array(O[:, j], "f8"); dv = np.array(DV[:, j], "f8"); d20 = np.array(DV20[:, j], "f8"); yh = SRC[j] == 1; L = LAST[j]
    d = {"p0": pf[k], "mc": m[k - 1], "dv20": d20[k - 1], "day0": c[k + 1] - c[k], "gap": np.where(yh & np.isfinite(o[k]) & (o[k] > .3) & (o[k] < 3), c[k + 1] + np.log(np.where(o[k] > 0, o[k], 1)) - c[k], np.nan), "vs": dv[k] / d20[k - 1]}
    for n, h in (("m5", 5), ("m21", 21), ("m63", 63), ("m126", 126), ("m252", 252)): d[n] = c[k] - c[k - h]
    d["hi52"] = np.array([c[x + 1] - c[x - 251:x + 2].max() for x in k]); d["sd60"] = np.array([np.std(z[z != 0]) if (z != 0).sum() > 20 else np.nan for z in (r[x - 60:x] for x in k)]); d["trd"] = np.array([np.isfinite(p[x - 60:x]).mean() for x in k])
    e_ = np.full(len(k), -1); io = np.zeros(len(k), bool); s0 = np.full(len(k), np.nan)
    for a, x in enumerate(k + 1):
        if yh and np.isfinite(o[x]) and .5 < o[x] < 2 and dv[x] > 0: e_[a], io[a], s0[a] = x, True, c[x + 1] + np.log(o[x])
        else:
            w = np.flatnonzero(np.isfinite(p[x:min(x + 3, L + 1)]))
            if len(w): e_[a] = x + w[0]; s0[a] = c[e_[a] + 1]
    d["ent"], d["io"] = e_, io
    for h in H:
        ok = (e_ >= 0) & (e_ + h <= T); x = np.where(ok, np.minimum(np.minimum(e_ + h, T), L + 1 + (END[j] == 2)), 0); s = np.clip(e_ + np.where(io, 0, 1), 0, T); s = np.minimum(s, x); d[f"x{h}"] = np.where(ok, np.expm1(c[x] - s0) - np.expm1(IW[x] - IW[s]), np.nan); d[f"z{h}"] = np.where(ok, np.expm1(cs[x] - s0 ) - np.expm1(IW[x] - IW[s]), np.nan)
    out.append(pd.concat([v.reset_index(drop=True), pd.DataFrame(d)], axis=1))
e = pd.concat(out, ignore_index=True); e = e[e.ent >= 0].reset_index(drop=True); e["y"] = yr[e.k]
for c_ in e.columns:
    if e[c_].dtype == "f8": e[c_] = e[c_].astype("f4")
# ---- history: how many of each filing in the 126 sessions before today
fl = pd.read_parquet(W / "flags.parquet"); F = {}; key = e.j.values.astype("i8") * 10000 + e.k.values
def count(t, w, incl=False):
    s = fl[fl.t.isin(t)]; ky = np.sort(s.j.values.astype("i8") * 10000 + s.k.values); hi = np.searchsorted(ky, key + (1 if incl else 0)); lo = np.searchsorted(ky, np.maximum(key - w, e.j.values.astype("i8") * 10000)); return (hi - lo).astype("f4")
for t in ["i1.01", "i2.01", "i2.03", "i3.01", "i3.02", "i3.03", "i4.01", "i5.01", "i5.02", "i5.03", "i8.01", "i7.01", "fD", "fS-1", "fS-3", "f424B3", "f424B5", "fEFFECT", "fS-8", "fPOS AM", "fUPLOAD", "fCORRESP", "f144", "fRW"]: F["h_" + t] = count([t], 126, True)
F["h_nt"] = count(["fNT 10-K", "fNT 10-Q"], 126, True); F["h_am"] = count(["f10-K/A", "f10-Q/A", "i4.02"], 126, True); F["h_13d"] = count(["fSC 13D", "fSCHEDULE 13D"], 126, True); F["h_13da"] = count(["fSC 13D/A"], 126, True); F["h_13g"] = count(["fSC 13G", "fSCHEDULE 13G"], 126, True); F["h_merge"] = count(["fDEFM14A", "fPREM14A", "fS-4", "fSC TO-T", "fSC 14D9", "f425"], 126, True)
# last earnings release before today: its reaction and age; accounts of the last report; insider buys
er = e[e["i2.02"] == 1][["j", "k", "day0"]]; ky = er.j.values.astype("i8") * 10000 + er.k.values; i = np.searchsorted(ky, key) - 1; ok = (i >= 0) & (er.j.values[np.maximum(i, 0)] == e.j.values); F["pr_day0"] = np.where(ok, er.day0.values[np.maximum(i, 0)], np.nan); F["pr_age"] = np.where(ok, e.k.values - er.k.values[np.maximum(i, 0)], np.nan)
b_ = duckdb.sql(f"select cik, kd::date d, sum(val) v, count(distinct ins) n from '{F19}/buys.parquet' where kd>='2010-06-01' and val between 1000 and 5e7 and not ten group by 1,2").df(); b_["j"] = b_.cik.map(JX); b_ = b_.dropna(subset=["j"]); b_["k"] = np.searchsorted(days, b_.d.values.astype("datetime64[D]")) + 1; b_ = b_.sort_values(["j", "k"]); ky = (b_.j.values * 10000 + b_.k.values).astype("i8"); cv = np.r_[0, np.cumsum(b_.v.values)]; i1, i0 = np.searchsorted(ky, key, side="right"), np.searchsorted(ky, np.maximum(key - 63, e.j.values.astype("i8") * 10000)); F["ins"] = (cv[i1] - cv[i0]) / e.mc.values
z = np.load(UF / "evt2.npz"); nm = z["names"]; use = [q for q, n in enumerate(nm) if n[:2] in ("f_", "v_")]; fj, fa = z["j"].astype("i8"), z["a"].astype("i8"); o = np.argsort(fj * 10000 + fa, kind="stable"); ky = (fj * 10000 + fa)[o]; i = np.searchsorted(ky, key, side="right") - 1; ok = (i >= 0) & (fj[o][np.maximum(i, 0)] == e.j.values) & (key - ky[np.maximum(i, 0)] < 200); r = o[np.maximum(i, 0)]; FX = z["X"][:, use][r]; FX[~ok] = np.nan; F["rep_age"] = np.where(ok, key - ky[np.maximum(i, 0)], np.nan)
base = ["day0", "gap", "vs", "m5", "m21", "m63", "m126", "m252", "hi52", "sd60", "trd", "ni", "pre", "am"] + ["i" + i for i in ITS]; e["lmc"], e["to"], e["lp"] = np.log(e.mc), np.log((e.dv20 / e.mc).clip(1e-7, 10)), np.log(e.p0.clip(.05)); base += ["lmc", "to", "lp"]
X = np.c_[e[base].values.astype("f4"), np.stack([np.asarray(v, "f4") for v in F.values()], 1), FX.astype("f4")]; np.savez(W / "k8_x.npz", X=X, names=np.r_[np.array(base), np.array(list(F)), nm[use]]); e.to_parquet(W / "k8_tab.parquet"); print(X.shape, e.y.value_counts().sort_index().to_dict(), "accounts known", ok.mean().round(2), "opens", e.io.mean().round(2))

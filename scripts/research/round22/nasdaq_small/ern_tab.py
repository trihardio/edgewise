"""Earnings-release table (8-K item 2.02) for companies of $25m to $1.5bn, decision at the CLOSE of the first session that knew the release; fills at the next open (Yahoo names) or the next printed close.
-> data/ern_tab.parquet: day0 return, opening jump, volume spike, facts, returns from the fill for a long (unexplained last print = -50%) minus IWM"""
from lib22 import *; np.seterr(all="ignore")
K8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "an", "items", "et", "ni"]); q = K8[K8["items"].fillna("").str.contains("2.02", regex=False) & (K8.k > 260) & (K8.k < T - 1)].sort_values(["j", "k"]).drop_duplicates(["j", "k"])
IW = np.r_[0, np.cumsum(np.log1p(B["IWM"]))]; H = (5, 10, 21, 42, 63, 84); out = []
for j, v in q.groupby("j"):
    k = v.k.values; k = k[k + 1 <= LAST[j]]; v = v[v.k + 1 <= LAST[j]]
    if not len(k): continue
    m = np.array(MC[:, j]); u = (m[k - 1] >= 2.5e7) & (m[k - 1] < 1.5e9); k, v = k[u], v[u]
    if not len(k): continue
    p = np.array(P[:, j], "f8"); pf = pd.Series(p).ffill(limit=10).values; c = np.array(CL[:, j], "f8"); r = np.array(R[:, j], "f8"); o = np.array(O[:, j], "f8"); dv = np.array(DV[:, j], "f8"); d20 = np.array(DV20[:, j], "f8"); yh = SRC[j] == 1; L = LAST[j]
    d = {"j": np.full(len(k), j), "k": k, "p0": pf[k], "mc": m[k - 1], "dv20": d20[k - 1], "day0": c[k + 1] - c[k], "gap": np.where(yh & np.isfinite(o[k]) & (o[k] > .3) & (o[k] < 3), c[k + 1] + np.log(np.where(o[k] > 0, o[k], 1)) - c[k], np.nan), "vs": dv[k] / d20[k - 1], "print0": np.isfinite(p[k])}
    for n, h in (("m5", 5), ("m21", 21), ("m63", 63), ("m126", 126), ("m252", 252)): d[n] = c[k] - c[np.maximum(k - h, 0)]
    d["hi52"] = np.array([c[x + 1] - c[max(0, x - 251):x + 2].max() for x in k]); d["sd60"] = np.array([np.std(z[z != 0]) if (z != 0).sum() > 20 else np.nan for z in (r[max(0, x - 60):x] for x in k)]); d["trd"] = np.array([np.isfinite(p[max(0, x - 60):x]).mean() for x in k])
    e_ = np.full(len(k), -1); io = np.zeros(len(k), bool); s0 = np.full(len(k), np.nan)
    for a, x in enumerate(k + 1):
        if x >= T: continue
        if yh and np.isfinite(o[x]) and .5 < o[x] < 2 and dv[x] > 0: e_[a], io[a], s0[a] = x, True, c[x + 1] + np.log(o[x])
        else:
            w = np.flatnonzero(np.isfinite(p[x:min(x + 3, L + 1)]))
            if len(w): e_[a] = x + w[0]; s0[a] = c[e_[a] + 1]
    d["ent"], d["io"] = e_, io
    for h in H:
        x = np.minimum(np.minimum(e_ + h, T), L + 1 + (END[j] == 2)); x2 = np.where(e_ + h <= T, x, 0); s = np.minimum(e_ + np.where(io, 0, 1), T); d[f"x{h}"] = np.where((e_ >= 0) & (e_ + h <= T), np.expm1(c[np.minimum(x2, T)] - s0) - np.expm1(IW[np.minimum(x2, T)] - IW[s]), np.nan)
    d["an"] = v.an.values; d["ni"] = v.ni.values; d["am"] = ((v.et.dt.hour * 60 + v.et.dt.minute) < 9 * 60 + 25).values; out.append(pd.DataFrame(d))
e = pd.concat(out, ignore_index=True); e = e[e.ent >= 0]; e["y"] = yr[e.k]; f4 = [c for c in e.columns if e[c].dtype == "f8"]; e[f4] = e[f4].astype("f4"); e.to_parquet(W / "ern_tab.parquet"); print(len(e), e.y.value_counts().sort_index().to_dict(), "Yahoo open", e.io.mean().round(2))
t = e[(e.p0 >= 2) & (e.mc >= 5e7)]
for b, lo, hi in (("50-150m", 5e7, 1.5e8), ("150-300m", 1.5e8, 3e8), ("300m-1bn", 3e8, 1e9)):
    for a, z in ((-2, -.1), (-.1, -.03), (-.03, .03), (.03, .06), (.06, .1), (.1, .2), (.2, 3)):
        u = t[(t.mc >= lo) & (t.mc < hi) & (t.day0 >= a) & (t.day0 < z)]; print(f"{b:9s} day0 {a:5.2f} to {z:4.2f} n{len(u):6d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(u[f"x{h}"], u.k)[0], cm(u[f"x{h}"], u.k)[1]) for h in (5, 21, 63)), "| 63 to18 %.1f 19on %.1f med %.1f" % (100 * u.x63[u.y <= 2018].clip(-1, 3).mean(), 100 * u.x63[u.y > 2018].clip(-1, 3).mean(), 100 * u.x63.median()))

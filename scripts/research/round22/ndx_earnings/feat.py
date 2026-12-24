"""Facts about a company at the close two sessions before its results (e = rd-2), and season facts. -> data/feat.parquet (rows of events()). Fill for a position through the report: close of rd-1."""
from lab import *
k = events().reset_index(drop=True); q, t = k.q.values, k.rd.values; e = t - 2; n = len(k); A = np.array(abn()); C = np.array(cabn()); f = lambda a, b: C[np.clip(b + 1, 0, T), q] - C[np.clip(a, 0, T), q]
z0 = np.clip(k.x0 / k.sd.clip(.008), -8, 8); k["z0"] = z0; k["bad"] = ~k.prt; g = k.groupby("q"); o = {}
for i in (1, 2, 3, 4): o[f"L{i}"] = g.z0.shift(i).values
o["Lm"] = np.nanmean(np.column_stack([o[f"L{i}"] for i in (1, 2, 3, 4)]), 1); L = pd.DataFrame({i: g.z0.shift(i) for i in range(1, 9)}); o["Lmean8"] = L.mean(1).values; o["Labs8"] = L.abs().mean(1).values; o["same"] = np.nanmean(L[[4, 8]].values, 1)
pos = (L > .5).where(L.notna()); st = np.zeros(n)
for i in range(1, 9): st = np.where((st == i - 1) & (pos[i] == 1), i, st)
neg = (L < -.5).where(L.notna()); sn = np.zeros(n)
for i in range(1, 9): sn = np.where((sn == i - 1) & (neg[i] == 1), i, sn)
o["streak"] = st - sn; o["P1"] = (g.post21.shift(1) / g.sd.shift(1).clip(.008) / 4.6).values; o["P1"] = np.where(g.rd.shift(1).values + 21 <= e, o["P1"], np.nan)
sdv = k.sd.clip(.008).values
for h in (1, 3, 5, 10, 21, 63): o[f"m{h}"] = f(e - h + 1, e) / sdv / np.sqrt(h)
o["m252"] = np.where(e > 252, f(e - 252, e - 22), np.nan) / sdv / 15; prev = g.rd.shift(1).values
o["sinceL"] = np.where(np.isfinite(prev), f(np.nan_to_num(prev, nan=0).astype(int) + 1, e), np.nan) / sdv / 8
# when it reports against last year (252 sessions earlier), and how long since the last report
ly = g.rd.shift(4).values; o["late"] = np.where(np.abs(t - ly - 252) <= 25, t - ly - 252, np.nan); o["gapq"] = np.where(t - prev < 130, t - prev, np.nan); o["amc"] = (k.when == "A").astype(float).values
# peers of this season: reactions of linked names in the last 5 and 30 sessions, own move on those days
PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); X = np.full((T, N), np.nan, "f4"); ok = k.prt.values; X[t[ok], q[ok]] = z0.values[ok]
s2 = sic // 10; big = np.array(np.load(D / "pan_MC.npy", mmap_mode="r"))
PF = np.full((n, 9), np.nan, "f4"); sd_ = np.array(next(facts()))
for r in range(n):
    if e[r] < 60: continue
    p, w = PI[mi[e[r]], q[r]], PW[mi[e[r]], q[r]]
    if p[0] < 0: continue
    h = w >= .15; p, w = p[h], w[h]
    if not len(p): continue
    a = X[e[r] - 29:e[r] + 1][:, p]; v = np.isfinite(a); sw = (v * w).sum()
    if sw > 0:
        d = (v * w).sum(1); own = A[e[r] - 29:e[r] + 1, q[r]] / sdv[r]; PF[r, 0] = (np.nan_to_num(a) * w).sum() / sw; PF[r, 1] = (d * own).sum() / sw; PF[r, 2] = v.sum(); b = v[-5:]; sb = (b * w).sum(); PF[r, 3] = (np.nan_to_num(a[-5:]) * w).sum() / sb if sb > 0 else np.nan
        PF[r, 6] = ((v * w).sum(1) > 0) @ own                                    # its whole move on days a linked name reported
    c = C[e[r] + 1, p] - C[e[r] - 20, p]; PF[r, 4] = (c * w).sum() / w.sum() / sdv[r] / 4.6; c = C[e[r] + 1, p] - C[e[r] - 4, p]; PF[r, 5] = (c * w).sum() / w.sum() / sdv[r] / 2.2; PF[r, 7] = w.mean(); PF[r, 8] = v.sum() / len(p)
for i, c in enumerate(["pz30", "own_on_pz", "np30", "pz5", "pm21", "pm5", "own_pdays", "link", "pshare"]): o[c] = PF[:, i]
o["pgap21"] = o["pm21"] - f(e - 20, e) / sdv / 4.6
# season so far: average reaction of everybody ($2bn+) over the last 10 and 40 sessions; same 3-digit industry in the last 40
b = pd.DataFrame({"t": t, "z": z0.values, "m": ok & (k.mc.values >= 2e9)}); b = b[b.m].groupby("t").z.agg(["sum", "count"]).reindex(range(T)).fillna(0); cs = np.vstack([[0, 0], np.cumsum(b.values, 0)])
for w in (10, 40): u = cs[e + 1] - cs[np.maximum(e + 1 - w, 0)]; o[f"sea{w}"] = u[:, 0] / np.maximum(u[:, 1], 1)
o["crowd"] = np.log1p(b["count"].values[t]); ix = {}
for i in np.flatnonzero(ok): ix.setdefault(s2[q[i]], []).append(i)
si = np.full(n, np.nan)
for s, l in ix.items():
    l = np.array(l); l = l[np.argsort(t[l], kind="stable")]; tt = t[l]; cz = np.r_[0, np.cumsum(np.nan_to_num(z0.values[l]))]; a, b_ = np.searchsorted(tt, e[l] - 39), np.searchsorted(tt, e[l], side="right"); si[l] = np.where(b_ - a >= 2, (cz[b_] - cz[a]) / np.maximum(b_ - a, 1), np.nan)
o["ind40"] = si
lq = np.r_[0, np.cumsum(np.log1p(qqq))]
for h in (5, 21, 63): o[f"q{h}"] = lq[e + 1] - lq[np.maximum(e + 1 - h, 0)]
o["qvol"] = pd.Series(qqq).rolling(21).std().values[e]; p = pd.DataFrame(np.array(P)).ffill(limit=5); hi = np.array(cabn())  # 52-week high on abnormal returns, no split trouble
o["hi"] = np.array([C[max(0, a - 250):a + 2, j].max() - C[a + 1, j] for a, j in zip(e, q)]) / sdv / 15
o["lsize"] = np.log(k.mc.values); o["ldv"] = np.log(k.dv.replace(0, np.nan).values / k.mc.values); o["lsd"] = np.log(sdv); o["beta"] = k.beta.values; dv5 = pd.DataFrame(np.array(DV)).rolling(5, min_periods=3).mean().values[e, q]; o["dvr"] = np.log(np.where(dv5 > 0, dv5, np.nan) / k.dv.replace(0, np.nan).values)
F_ = pd.DataFrame(o).astype("f4"); names = list(F_.columns); F_ = pd.concat([k[["q", "an", "et", "when", "rd", "mc", "dv", "sd", "p", "prt", "nas", "mem", "y", "x0", "xm1", "xp1", "post1", "post5", "post10", "post21", "post63", "cnt"]], F_], axis=1); F_.to_parquet(D / "feat.parquet"); print(len(F_), len(names), names); print(F_[names].isna().mean().round(2).to_dict())

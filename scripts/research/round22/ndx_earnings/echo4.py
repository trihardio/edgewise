"""ECHO BOOK, auction version: everything is known at 09:24. Leaders = companies whose results came out after yesterday's 15:50 or this morning before 09:25 and that traded in at least 3 pre-market minutes; signal from their last trade by 09:24 against yesterday's close.
Two rules: R = |signal| > bar; S = learned score (trees fitted on the daily table of earlier years, ra9.py's facts without the own open) fed with the pre-market values. Orders for the 09:30 auction, out at the close. -> data/echo4.parquet"""
import echo
from echo import *
sys.path.insert(0, str(D.parents[2] / "round20/us_text")); import gbm
A = np.array(abn()); OC_ = np.nan_to_num(np.array(oc())); sd_ = np.nan_to_num(np.array(next(facts())), nan=.02).clip(.008); P_ = np.array(P); ev = events(); ev = ev[ev.prt]; Rd = np.full((N, ev.groupby("q").size().max()), -1, "i4")
for q, g in ev.groupby("q"): Rd[q, :len(g)] = np.sort(g.rd.values)
def feats(d, H):
    """facts of the echo for rows d (t, q, mc, dv, sd, r5, nas, be) from the leaders' moves H (T x N, in sd)"""
    t, q = d.t.values, d.q.values; p, w = PI[mi[t], q], PW[mi[t], q]; a = H[t[:, None], p]; h = np.isfinite(a) & (w >= .2); ww = np.where(h, w, 0); aw = ww * np.nan_to_num(a); sg = aw.sum(1); j = np.abs(aw).argmax(1); i = np.arange(len(d)); L = p[i, j]; lg = np.nan_to_num(a[i, j]); s = np.sign(sg)
    cnt = (np.where(Rd[L] >= 0, Rd[L], 10 ** 6) < t[:, None]).sum(1); X, XX, Y1, n = (np.zeros(len(d)) for _ in range(4))
    for b in range(1, 9): e = cnt - b; ok = e >= 0; k_ = np.where(ok, Rd[L, np.maximum(e, 0)], 0); ok &= k_ > 100; zl = np.clip(A[k_, L] / sd_[k_ - 1, L], -8, 8); zq = np.clip(A[k_, q] / sd_[k_ - 1, q], -5, 5); zo = np.clip(OC_[k_, q] / sd_[k_ - 1, q], -5, 5); X += np.where(ok, zl * zq, 0); XX += np.where(ok, zl ** 2, 0); Y1 += np.where(ok, np.sign(zl) * zo, 0); n += ok
    hb = X / (XX + 20); c = np.bincount(t[np.abs(sg) > .8], minlength=T); BB = np.zeros((T, N), bool); BB[k_b.rd, k_b.q] = True; sB = np.where(BB[t[:, None], p], aw, 0).sum(1); pr = P_[t - 1, q]; lq = sic[q] // 100 == sic[L] // 100
    F = np.column_stack([np.abs(sg), s * hb * lg, hb, Y1 / (n + 4), n, ww.sum(1), ww.max(1), h.sum(1), np.abs(aw).max(1) / (np.abs(aw).sum(1) + 1e-9), np.abs(lg), np.log(d.mc), np.log(d.dv), np.log(d.dv / d.mc), np.log(d.sd), sB / np.where(sg == 0, 1, sg), s * d.r5 / d.sd, s, np.log(pr), lq, d.nas, d.be, np.log(np.maximum(c[t], 1))]).astype("f4"); return F, sg, L, pr
k_b = events(); k_b = k_b[k_b.prt & (k_b.when == "B")]; GAP = A - np.array(oc()); k2 = events(); k2 = k2[k2.prt & k2.when.isin(["A", "B"])]; HD = np.full((T, N), np.nan, "f4"); HD[k2.rd, k2.q] = (GAP[k2.rd, k2.q] / k2.sd.clip(.008)).clip(-10, 10)
b6 = r[r.dv < 1e8].reset_index(drop=True); Fd, sgd, _, _ = feats(b6, HD); tr0 = np.abs(sgd) > .8; Yd = np.clip(np.sign(sgd) * b6.oc.values / b6.sd.values.clip(.008), -5, 5); v4 = v[v.dv < 1e8].reset_index(drop=True); Fp, sgp, L, pr = feats(v4, HPM); Fo, sgo, _, _ = feats(v4, H30); print("daily rows", int(tr0.sum()), "minute rows", len(v4), "with pre-market signal > .8:", int((np.abs(sgp) > .8).sum()))
for c, F_, sg in (("gp", Fp, sgp), ("go", Fo, sgo)): v4[c] = 0.
gd = np.zeros(len(b6))
for yy in range(2013, 2027):
    m = tr0 & (b6.y.values < yy); B, E = gbm.bins(Fd[m]); mu = Yd[m].mean(); ms_ = [gbm.fit(B, (Yd[m] - mu).astype("f4"), ntree=100, depth=3, lr=.05, lam=500., minleaf=800, col=.4, row=.5, seed=i) for i in (1, 2, 3)]; f = lambda Z: mu + sum(gbm.predict(gbm.bins(Z, E)[0], m_) for m_ in ms_) / 3; te = v4.y.values == yy; td = b6.y.values == yy
    if te.any():
        for c, F_ in (("gp", Fp), ("go", Fo)): v4.loc[te, c] = f(F_[te]) * v4.sd.values[te].clip(.008) * 1e4
    if td.any(): gd[td] = f(Fd[td]) * b6.sd.values[td].clip(.008) * 1e4
v4["sp"] = np.sign(sgp); v4["so"] = np.sign(sgo); v4["asp"] = np.abs(sgp); v4["aso"] = np.abs(sgo); v4["lead4"] = L; v4["pr"] = pr; v4.loc[v4.asp < .8, "gp"] = 0; v4.loc[v4.aso < .8, "go"] = 0; b6["gd"] = np.where(tr0, gd, 0); b6["sd_sign"] = np.sign(sgd); b6["asg"] = np.abs(sgd); b6[["t", "q", "gd", "sd_sign", "asg", "oc", "be", "mc", "dv", "sd", "y"]].to_parquet(D / "echo4_daily.parquet"); v4.to_parquet(D / "echo4.parquet")
def tb(lab, g, s): print(lab.ljust(38), "n %5d d %4d" % (len(g), g.t.nunique()), " ".join("%s %+.0f(%.1f)" % (c[2:], 1e4 * (a := tstat((s * g[c])[np.isfinite(g[c]) & (g[c].abs() < .5)].clip(-.2, .2), g.t[np.isfinite(g[c]) & (g[c].abs() < .5)]))[0], a[1]) for c in ("r_o30", "r_o31", "r_o32", "r_o35", "r_o45")), flush=True)
for th in (20, 30, 40, 50, 60, 80): g = v4[v4.gp > th]; tb(f"score on pre-market > {th}", g, g.sp)
for th in (1.5, 2, 2.5, 3): g = v4[v4.asp > th]; tb(f"|pre-market signal| > {th}", g, g.sp)
for th in (30, 50): g = v4[v4.go > th]; tb(f"score on opening prints > {th}", g, g.so)
for a, b in ((2013, 2016), (2017, 2019), (2020, 2022), (2023, 2026)): g = v4[(v4.gp > 30) & v4.y.between(a, b)]; tb(f"score > 30, {a}-{b}", g, g.sp)
for lab, s, m in (("rule", v4.sp, v4.asp > 2), ("score 30", v4.sp, v4.gp > 30), ("score 40", v4.sp, v4.gp > 40), ("score 50", v4.sp, v4.gp > 50)):
    g = v4[m]
    for px, rt in (("r_o30", 10e-4), ("r_o30", 20e-4), ("r_o31", 10e-4), ("r_o31", 20e-4), ("r_o31", 30e-4)): show(f"{lab} {px[2:]} rt{rt * 1e4:.0f}", *run(g, s[m], px=px, rt=rt, det=True))

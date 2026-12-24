"""The report table of Filing Drift (round 20's facts, round 21's clock), rebuilt so that a company that died keeps its reports. usage: build.py old|new
old: original prices, a print on the evening before the fill as in the lab (check against data/ev_qo.npz of filing_drift_2). new: prices of panel2.py, last print up to 5 sessions old, first print within 3 sessions after, sold at the first print after the holding time.
-> data/ev_<mode>.npz (X, names, j, a, a0, e0, mc, px, hs, opn, g0, y10, y21, y42, kind) and data/Rs_<mode>.npy (daily returns for the simulator, T x N)"""
import sys, duckdb, numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore"); np.seterr(all="ignore"); H = Path(__file__).resolve().parent; RS = H.parents[1]; F19 = RS / "round19/us_factory/data"; UF = RS / "round20/us_fundamentals"; W = H / "data"; mode = sys.argv[1]; NEW = mode == "new"
z = np.load(F19 / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); T, N = len(days), len(ciks); q2 = np.load(W / "p2.npz"); js, last2, src2 = q2["js"], q2["last"], q2["src2"]; ps = np.full(N, -1); ps[js] = np.arange(len(js)); LAST = LAST.copy()
if NEW: LAST[js] = last2
O_ = {k: np.load(F19 / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC", "DV20")}; N_ = {k: np.load(W / f"p2_{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC", "HS")}
col = lambda k, j: np.array((N_ if NEW and SRC[j] == 0 else O_)[k][:, ps[j] if NEW and SRC[j] == 0 else j], "f8")
# clock of every report
v = np.load(UF / "data/ev.npz"); j, a = v["j"], v["a"].astype(int); tf = W / "times.parquet"
if not tf.exists():
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2; set TimeZone='America/New_York'"); c.register("cc", pd.DataFrame({"cik": ciks[np.unique(j)].astype(str), "j": np.unique(j)}))
    t = c.execute(f"select j, accession_number an, min(accepted_at)::timestamp et, min(greatest(accepted_at::date,filed_date::date)) ad from read_parquet('{UF}/data/wide/*.parquet') join cc using(cik) where form in ('10-K','10-Q','10-KT','10-QT') group by 1,2").df(); t["a"] = np.searchsorted(days, t.ad.values.astype("datetime64[D]")); t = t.sort_values(["j", "a", "et"]).drop_duplicates(["j", "a"]); r = pd.DataFrame({"j": j, "a": a}).merge(t, on=["j", "a"], how="left"); assert len(r) == len(a); r[["et"]].to_parquet(tf)
et = pd.to_datetime(pd.read_parquet(tf).et); good = et.notna().values; d = et.values.astype("datetime64[D]"); m = (et.dt.hour * 60 + et.dt.minute).fillna(0).values; s = np.searchsorted(days, d); trad = (s < T) & (days[np.minimum(s, T - 1)] == d); mid, late = trad & (m + 30 >= 570) & (m + 30 < 955), trad & (m + 30 >= 955)
sq = np.where(good, np.where(late, s + 1, s), T + 9); oq = good & ~mid; oq = np.where(sq >= a + 1, good, oq); sq = np.clip(np.minimum(sq, a + 1), 261, T - 1)
use = (a >= 260) & (a < T - 2) & (a <= LAST[j]) & np.isfinite(v["roa"]); ix = np.flatnonzero(use); ix = ix[np.argsort(j[ix], kind="stable")]; J, i0 = np.unique(j[ix], return_index=True); i1 = np.r_[i0[1:], len(ix)]
y_ = lambda s_: (duckdb.sql(f"select d,c from '{F19}/yh.parquet' where sym='{s_}' and d>='2009-11-25' order by d").df(), duckdb.sql(f"select report_date::date d, amount::double a from '{F19}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s_}'").df())
def etf(s_): y, dv = y_(s_); y.index = y.d.values.astype("datetime64[D]"); y = y[~y.index.duplicated()].c; dv = pd.Series(dv.a.values, dv.d.values.astype("datetime64[D]")); return ((y + dv.reindex(y.index).fillna(0)) / y.shift(1) - 1).reindex(days).fillna(0).values
I = np.r_[0, np.cumsum(np.log1p(etf("IWM")))]
b = np.load(UF / "data/base.npz"); tt = b["t"]; HS = b["hs"].copy(); bm = b["mc"]; lm = np.log10(np.where(bm > 0, bm, np.nan)); g = np.clip(np.nan_to_num((lm - 7.5) * 2, nan=0), 0, 7).astype(int); med = np.full((len(tt), 8), np.nan)
for q in range(len(tt)):
    for k in range(8): u = HS[q, g[q] == k]; med[q, k] = np.nanmedian(u) if np.isfinite(u).sum() > 10 else [.02, .012, .008, .005, .003, .002, .0012, .0006][k]
k8 = pd.read_parquet(RS / "round20/us_text/data/k8.parquet"); k8 = k8[(k8.k > 0) & ~k8.am].sort_values(["j", "k"]); IT = ("3.02", "5.02", "1.01", "8.01", "7.01"); K8 = {q: (w.k.values, w["items"].fillna("").values.astype(str)) for q, w in k8.groupby("j")}; del k8
bu = duckdb.sql(f"select cik, kd::date d, sum(val) v, count(distinct ins) n from '{F19}/buys.parquet' where kd>='2010-06-01' and val between 1000 and 5e7 and not ten group by 1,2").df(); bu["j"] = bu.cik.map({q: x for x, q in enumerate(ciks)}); bu = bu.dropna(subset=["j"]); bu["k"] = np.searchsorted(days, bu.d.values.astype("datetime64[D]")) + 1; BU = {int(q): (w.k.values, w.v.values, w.n.values) for q, w in bu.sort_values(["j", "k"]).groupby("j")}
Rs = np.lib.format.open_memmap(W / f"Rs_{mode}.npy", "w+", "f4", (T, N), fortran_order=True); fac = [k for k in v.files if k not in ("j", "k", "a") and (not k.startswith("r") or k in ("roa", "rea", "rda", "rds"))]; raw = {k: v[k] for k in v.files if k.startswith("r") and k not in ("roa", "rea", "rda", "rds")}; FF = np.stack([v[k] for k in fac], 1).astype("f4")
VN = dict(ep="rNI", cfp="rCFO", sp="rREV", fcfp="rFCF", bp="rEQ", repp="rREP", divp="rDIV", issp="rISS", rdp="rRD", sbcp="rSBC", cashp="rCASH", ncav="rNCA", dep="rqdNI", debtp="rDEBT"); out = []; pe_ = days[np.minimum(a, T - 1)] - np.nan_to_num(v["late"]).astype(int)
posJ = {q: x for x, q in enumerate(J)}
for q in range(N):
    r = np.nan_to_num(col("R", q)); p = col("P", q); L_ = LAST[q]; dead = END[q] == 2 and L_ < T - 1
    if dead: r[L_ + 1] = -.5
    h = np.flatnonzero(np.isfinite(p)); C = np.r_[0, np.cumsum(np.log1p(np.maximum(r, -.99)))]; B = C
    if NEW and SRC[q] == 0 and len(h):   # path that shows the next print up to 10 sessions ahead: a sale on an empty day gets the first price after it
        nx = np.searchsorted(h, np.arange(T)); hh = h[np.minimum(nx, len(h) - 1)]; w = (nx < len(h)) & (hh - np.arange(T) <= 10); B = np.r_[0, np.where(w, C[hh + 1], C[1:])]; Rs[:, q] = np.expm1(np.diff(B))
    else: Rs[:, q] = np.expm1(np.diff(C))
    if q not in posJ: continue
    e = ix[i0[posJ[q]]:i1[posJ[q]]]; s = sq[e]; t = s - 1; a_ = a[e]; n = len(e); mc_ = col("MC", q); o = col("O", q); lc = np.searchsorted(h, t, side="right") - 1
    if not len(h): continue
    ld = np.where(lc >= 0, t - h[np.maximum(lc, 0)], 999); px = np.where(lc >= 0, p[h[np.maximum(lc, 0)]], np.nan); mc = mc_[t]; m0 = mc_[a_]; mc = np.where(np.isfinite(mc), mc, m0); pa = p[a_]
    ok = (ld <= 5) & (px >= 2) & (mc >= 5e7) if NEW else (pa >= 2) & (m0 >= 5e7)
    if not ok.any(): continue
    e, s, t, a_, mc, px, ld = (x[ok] for x in (e, s, t, a_, mc, px, ld)); n = len(e); X = {}; tr = lambda x, y: C[y + 1] - C[np.maximum(x, 0) + 1]
    for nm, k in (("r1", 1), ("r5", 5), ("r21", 21), ("r63", 63), ("r126", 126)): X["m_" + nm] = tr(t - k, t)
    X["m_r12_1"] = tr(t - 252, t - 21); X["m_x5"] = X["m_r5"] - (I[t + 1] - I[t - 4]); S_ = pd.Series(C[1:]); X["m_hi52"] = C[t + 1] - S_.rolling(252, min_periods=120).max().values[t]; X["m_sd60"] = pd.Series(np.log1p(np.maximum(r, -.99))).rolling(60, min_periods=30).std().values[t]; X["m_mc"] = np.log(mc)
    dv = O_["DV20"][:, q] if not (NEW and SRC[q] == 0) else pd.Series(col("DV", q)).rolling(20, min_periods=5).mean().values; X["m_turn"] = np.asarray(dv, "f8")[t] / mc; rn = lambda k: raw[k][e].astype("f8"); ev = np.maximum(mc + np.nan_to_num(rn("rDEBT")) - np.nan_to_num(rn("rCASH")), .1 * mc) if False else np.maximum(mc + rn("rDEBT") - rn("rCASH"), .1 * mc)
    for k, nm in VN.items(): X["v_" + k] = rn(nm) / mc
    X["v_gpev"] = rn("rGP") / ev; X["v_oiev"] = rn("rOI") / ev; X["v_nrep"] = (rn("rREP") - rn("rISS")) / mc
    fx = FF[e]; kk, it = K8.get(q, (np.zeros(0, int), np.zeros(0, str))); is2 = np.array(["2.02" in x for x in it], bool); k2 = kk[is2] if len(kk) else kk; u = np.searchsorted(k2, a_ + 1, side="right") - 1; ka = np.where(u >= 0, k2[np.maximum(u, 0)], -9999) if len(k2) else np.full(n, -9999)
    lateh = v["late"][e]; okr = (ka >= 1) & np.isfinite(lateh) & ((days[np.clip(ka, 0, T - 1)] - pe_[e]).astype(int) >= 10); lr = lambda x, y: tr(x, y) - (I[y + 1] - I[np.maximum(x, 0) + 1]); mv = t != a_
    kn = np.where(mv, okr & (ka <= t + 1), (a_ + 1 - ka <= 120)); G = {}; G["g_age"] = np.where(kn, t + 1 - ka, np.nan); G["g_rx"] = np.where(kn & (ka <= t), lr(np.maximum(ka, 1) - 1, np.minimum(np.maximum(ka, 0), t)), np.nan); G["g_since"] = np.where(kn & (ka < t), lr(np.minimum(np.maximum(ka, 0), t), t), np.nan)
    G["g_n8k"] = np.searchsorted(kk, t + 1, side="right") - np.searchsorted(kk, t - 62)
    for i_ in IT: w = kk[np.array([i_ in x for x in it], bool)] if len(kk) else kk; G["g_" + i_] = np.searchsorted(w, t + 1, side="right") - np.searchsorted(w, t - 62)
    bk, bv, bn = BU.get(q, (np.zeros(0, int), np.zeros(0), np.zeros(0))); x1, x0 = np.searchsorted(bk, a_, side="right"), np.searchsorted(bk, a_ - 62); cv, cn = np.r_[0, np.cumsum(bv)], np.r_[0, np.cumsum(bn)]; G["i_val"] = (cv[x1] - cv[x0]) / np.where(np.isfinite(m0[ok]), m0[ok], mc); G["i_n"] = cn[x1] - cn[x0]
    XX = np.c_[np.stack([np.asarray(x, "f4") for x in X.values()], 1), fx, np.stack([np.asarray(x, "f4") for x in G.values()], 1)]; names = list(X) + ["f_" + k for k in fac] + list(G)
    # fill: first real print from s to s+3; at the open when the clock allows it, the day is s and there is an open
    vol = col("DV", q); real = np.isfinite(p) & ~((vol == 0) & (SRC[q] == 1)); e0 = np.full(n, -1); eo = np.full(n, np.nan)
    for w in (3, 2, 1, 0): y = np.minimum(s + w, T - 1); k = real[y] & (s + w < T); e0 = np.where(k, y, e0); eo = np.where(k, np.nan, eo) if w else np.where(k & oq[e] & (o[y] > .5) & (o[y] < 2), o[y], np.where(k, np.nan, eo))
    m_ = np.clip(np.searchsorted(tt, a_, side="right") - 1, 0, None); gm = np.clip(np.nan_to_num((np.log10(mc) - 7.5) * 2), 0, 7).astype(int); hs = np.where(np.isfinite(HS[m_, q]), HS[m_, q], 1.5 * med[m_, gm]); nohs = ~np.isfinite(HS[m_, q])
    if NEW and SRC[q] == 0: w = np.array(N_["HS"][:, ps[q]])[t]; hs = np.where(np.isfinite(w), w, hs); nohs = ~np.isfinite(w)
    Y = {}; g0 = np.where(np.isfinite(eo), 1 / eo, 1.); lastc = min(L_ + 1, T - 1)
    for Hh in (10, 21, 42): x1 = np.minimum(np.minimum(e0 + Hh, T - 1), np.maximum(lastc, e0)); Y[f"y{Hh}"] = np.where((e0 >= 0) & (e0 + Hh <= T - 1), g0 * np.exp(B[x1 + 1] - C[np.maximum(e0, 0) + 1]) - np.exp(I[x1 + 1] - I[np.maximum(e0, 0) + 1]), np.nan)
    out.append((XX, pd.DataFrame(dict(j=q, a=t, a0=a_, e0=e0, eo=eo, mc=mc, px=px, hs=np.clip(hs, .0002, .03), nohs=nohs, old=np.isfinite(p[a_]), ld=ld, row=e, **Y))))
Rs.flush(); X = np.concatenate([x for x, _ in out]); E = pd.concat([x for _, x in out], ignore_index=True); o = np.lexsort((E.j.values, E.a0.values)) if False else np.argsort(E.row.values, kind="stable"); X, E = X[o], E.iloc[o].reset_index(drop=True)
g = np.clip(((np.log10(E.mc.values) - 7.5) * 4).astype(int), 0, 14); hs = E.hs.values.copy(); s_ = np.argsort(E.a0.values, kind="stable")
for q in range(15):
    i = s_[g[s_] == q]
    if len(i) > 50: hs[i] = np.maximum(E.hs.values[i], pd.Series(np.where(E.nohs.values[i], np.nan, E.hs.values[i]) if NEW else E.hs.values[i]).rolling(400, min_periods=20).median().shift(1).bfill().values)
E["hsc"] = hs; E["src"] = SRC[E.j.values]; E["end"] = END[E.j.values]; E["snap"] = np.where(E.src == 0, src2[ps[E.j.values]], -1); np.save(W / f"X_{mode}.npy", X.astype("f4")); E.to_parquet(W / f"E_{mode}.parquet"); np.save(W / "names.npy", np.array(names)); print(mode, X.shape, "SEC-priced", (E.src == 0).mean().round(3), "bought at an open", np.isfinite(E.eo).mean().round(3), "no fill", (E.e0 < 0).mean().round(3))
if not NEW:
    w = np.load(RS / "round21/filing_drift_2/data/ev_qo.npz"); a1 = pd.DataFrame({"j": w["j"], "a0": w["a0"], "n": np.arange(len(w["j"]))}); mm = E.reset_index().merge(a1, on=["j", "a0"]); print("lab rows", len(a1), "mine", len(E), "matched", len(mm), "same evening", (mm.a.values == w["a"][mm.n.values]).mean().round(4)); nl = list(w["names"]); A, B_ = X[mm["index"].values], w["X"][mm.n.values]
    bad = [];
    for k, nm in enumerate(names): x, y = A[:, k], B_[:, nl.index(nm)]; f = np.isfinite(x) == np.isfinite(y); c = np.isfinite(x) & np.isfinite(y); same = np.isclose(x[c], y[c], rtol=2e-2, atol=2e-3).mean(); bad += [f"{nm} {f.mean():.3f}/{same:.3f}"] if min(f.mean(), same) < .995 else []
    print("facts that differ (share with same gaps / same values):", bad); print({k: float(np.nanmean(np.abs(mm[k].values - w[k][mm.n.values]) < .005)) for k in ("y21", "y42")}, "spread same", float(np.isclose(mm.hsc.values, w["hs"][mm.n.values], rtol=.02).mean()))

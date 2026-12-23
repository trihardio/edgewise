"""Untouched season (filings 1 October 2026 on). (1) The lab's live scores in my simulator with printed fills, for the whole of 2026. (2) My own facts and models, fitted on windows closed before 2026, on the same filings."""
from cmp import *; import cmp as K, mod
R = panel(); G2 = np.load("data/cmp.npz")["G2"]; _, nm = None, [(b, c_, H, n) for b in BANDS for c_ in (.97, .98, .99) for H in (10, 21, 42) for n in (10, 20)]; ch0, C = chain(G2, nm)
LV = H0 / "../us_fundamentals/data_live"; e = np.load(LV / "evt2.npz"); g = np.load(LV / "live_grand.npy"); s0 = int(np.searchsorted(days, np.datetime64("2026-10-01"))); P = np.load(R19 / "P.npy", mmap_mode="r")
a2 = e["a"].astype(int); old = np.flatnonzero((a < s0) & (GR > .97)); new = np.flatnonzero((a2 >= s0) & (g > .97) & (a2 + 1 < T)); w2 = np.array([next((b for b in (1, 2, 3) if a2[k] + b < T and np.isfinite(P[a2[k] + b, e["j"][k]])), 0) for k in new], int)
J, I, S, MC_, HC, PX, OK = (np.r_[x[old], y_[new] if len(y_) != len(new) else y_] for x, y_ in ((j, e["j"]), (a + W, a2[new] + w2), (GR, g), (mc, e["mc"]), (hsc, e["hsc"]), (px, e["px"]), (W > 0, w2 > 0)))
print("fresh picks > .97 any size", len(new), "in $50-300m", ((e["mc"][new] >= 5e7) & (e["mc"][new] < 3e8)).sum()); o = []
for b, cut, H, n in C[2026]:
    lo, hi = BANDS[b]; q = np.flatnonzero((S > cut) & (MC_ >= lo) & (MC_ < hi) & (HC < .015) & (PX >= 2) & OK); r, _, _ = book(R, J[q], I[q], S[q], HC[q] + .0005, H, n); o.append(r); print("  ", b, cut, H, n, "2026 without the season %", round(100 * (np.prod(1 + G2[nm.index((b, cut, H, n))][yr == 2026]) - 1), 1), "with it", round(100 * (np.prod(1 + r[yr == 2026]) - 1), 1))
ch1 = ch0.copy(); ch1[yr == 2026] = np.mean(o, 0)[yr == 2026]; s = show("corrected chain with the fresh season", ch1); m = yr >= 2016; pd.DataFrame(dict(date=days[m], ret=np.round(ch1[m], 7))).to_csv("returns_filing_drift_corrected.csv", index=False)
# my own model
x_, p_ = np.load("data/evL_a.npz", allow_pickle=True), np.load("data/evL_p.npz"); ix, t0, e0, m_, lp, hs = (p_[k] for k in ("ix", "t0", "e0", "mc", "lp", "hs")); u = np.flatnonzero((m_ >= 5e7) & (lp >= 1) & (days[t0] >= np.datetime64("2010-06-01"))); XA = x_["X"][ix[u]]; r = lambda k: x_["r_" + k][ix[u]] / m_[u]
V = np.array([r("ni"), r("s"), r("gp"), r("cf"), r("cf") - r("cx"), r("eq"), r("cash"), r("cash") - r("debt"), r("ca") - r("tl"), r("rd"), r("dni"), r("ds"), r("dgp"), r("dcf"), r("ta"), r("iss"), r("rep"), r("oi"), r("niq")], "f4").T; A_ = np.hstack([XA, V, p_["X"][u]]); na = XA.shape[1]; y0 = yr[t0[u]]; qt = days[t0[u]].astype("datetime64[M]").astype(int) // 3; tot = {}
for Y in (2025, 2026):
    te = np.flatnonzero(y0 == Y); j1 = np.searchsorted(days, np.datetime64(f"{Y}-01-01"))
    for H in (10, 21, 42):
        x = p_[f"x{H}"][u]; y = np.full(len(u), np.nan)
        for q in np.unique(qt):
            i = np.flatnonzero((qt == q) & np.isfinite(x))
            if len(i) > 50: v = np.clip(x[i], *np.quantile(x[i], [.01, .99])); y[i] = (v - v.mean()) / v.std()
        tr = np.flatnonzero(np.isfinite(y) & (e0[u] + H < j1) & (e0[u] >= 0))
        for nm_, F in (("all", slice(None)), ("acc", slice(0, na))):
            Q = A_[np.r_[tr, te]][:, F]; n = len(tr); B = mod.bins(Q, np.arange(n), 64); s_ = sum(mod.gbm(B[:n], y[tr], B[n:], sd * 100 + Y)[0] for sd in (1, 2)); tot.setdefault((nm_, H, "t"), np.full(len(u), np.nan))[te] = s_; B = mod.bins(Q, np.arange(n), 32); tot.setdefault((nm_, H, "r"), np.full(len(u), np.nan))[te] = mod.ridge(B[:n], y[tr], B[n:])
def rank250(v):
    o = np.full(len(v), np.nan); k = np.flatnonzero(np.isfinite(v)); k = k[np.argsort(t0[u][k], kind="stable")]; tt, vv = t0[u][k], v[k]
    for d in np.unique(tt):
        a_, b_, c_ = np.searchsorted(tt, d - 249), np.searchsorted(tt, d), np.searchsorted(tt, d, side="right"); w = np.sort(vv[a_:c_])
        if len(w) > 500: o[k[b_:c_]] = (np.searchsorted(w, vv[b_:c_]) + np.searchsorted(w, vv[b_:c_], side="right")) / 2 / len(w)
    return o
gr = rank250(sum(rank250(v) for v in tot.values())); band = (m_[u] >= 5e7) & (m_[u] < 3e8) & (lp[u] >= 2) & (np.nan_to_num(hs[u], nan=.007) < .015) & (e0[u] >= 0); x21 = p_["x21"][u]; f = band & (t0[u] >= s0)
print("my model, filings from October 2026: band", f.sum(), "closed", (f & np.isfinite(x21)).sum(), "over IWM %", round(100 * np.nanmean(x21[f]), 2)); k = f & np.isfinite(x21) & np.isfinite(gr); print("by fifth of my score", [round(100 * x21[k & (gr > l) & (gr <= l + .2)].mean(), 1) for l in (0, .2, .4, .6, .8)], "rank corr", round(float(np.corrcoef(gr[k].argsort().argsort(), x21[k].argsort().argsort())[0, 1]), 3))
for cut in (.95, .97, .98): q = k & (gr > cut); print("  > ", cut, "closed picks", q.sum(), "over IWM %", round(100 * x21[q].mean(), 2) if q.any() else "", "median", round(100 * np.median(x21[q]), 2) if q.any() else "")
ch_ = np.fmax(hs[u], .0057) + .0005
for cut, n in ((.98, 20), (.97, 20)): q = np.flatnonzero(band & (gr > cut) & (t0[u] >= s0)); rr, tr, _ = book(R, p_["j"][u][q], e0[u][q], gr[q], ch_[q], 21, n, start="2026-10-01"); print("my book", cut, n, "from 1 October %", round(100 * (np.prod(1 + rr[s0:]) - 1), 1), "closed", len(tr), "IWM", round(100 * (np.prod(1 + p_["iwm"][s0:]) - 1), 1))

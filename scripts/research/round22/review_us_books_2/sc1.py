"""My own first-day score: the round 21 reviewer's learner and facts, target = opening to close of the buying day over IWM, refitted each January. -> data/day.npz"""
from base import *; import os, sys
os.chdir(RS / "round21/review_filing_drift_2"); sys.path.insert(0, "."); from mod import gbm, bins, ridge
a, p = np.load("../../round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True), np.load("data/ev.npz"); u = np.load("data/scores.npz")["u"]; ix, t0, e0, f0, eo, mc = (p[k] for k in ("ix", "t0", "e0", "f0", "eo", "mc")); m = mc[u]; r = lambda k: a["r_" + k][ix[u]] / m
V = np.array([r("ni"), r("s"), r("gp"), r("cf"), r("cf") - r("cx"), r("eq"), r("cash"), r("cash") - r("debt"), r("ca") - r("tl"), r("rd"), r("dni"), r("ds"), r("dgp"), r("dcf"), r("ta"), r("iss"), r("rep"), r("oi"), r("niq")], "f4").T
A = np.hstack([a["X"][ix[u]], V, p["X"][u]]); e = e0[u]; x = np.where((e == f0[u]) & np.isfinite(eo[u]), 1 / eo[u] - 1 / iwo[np.maximum(e, 0)], np.nan); qt = days[t0[u]].astype("datetime64[M]").astype(int) // 3; y = np.full(len(u), np.nan)
for q in np.unique(qt):
    i = np.flatnonzero((qt == q) & np.isfinite(x))
    if len(i) > 50: v = np.clip(x[i], *np.quantile(x[i], [.01, .99])); y[i] = (v - v.mean()) / v.std()
yy = yr[t0[u]]; tree, lin = np.full(len(u), np.nan, "f4"), np.full(len(u), np.nan, "f4")
for Y in range(2013, 2027):
    j1 = np.searchsorted(days, np.datetime64(f"{Y}-01-01")); tr = np.flatnonzero(np.isfinite(y) & (e < j1) & (e >= 0)); te = np.flatnonzero(yy == Y); w = np.r_[tr, te]; k = len(tr); B = bins(A[w], np.arange(k), 32)
    o = 0
    for s in (1, 2): o = o + gbm(B[:k], y[tr], B[k:], s)[0] / 2
    tree[te] = o; lin[te] = ridge(B[:k], y[tr], B[k:]); g = np.isfinite(y[te]); print(Y, k, "rank corr tree, ridge", pd.Series(o[g]).corr(pd.Series(y[te][g]), method="spearman").round(3), pd.Series(lin[te][g]).corr(pd.Series(y[te][g]), method="spearman").round(3), flush=True)
np.savez(H_ / "data/day.npz", tree=tree, lin=lin, x=x)

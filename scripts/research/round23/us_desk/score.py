"""Day score on the repaired table (dead companies in, no fact that shows the price source): target = opening to close of the first buying day over IWM, rank inside the quarter, refitted each January on earlier
years; same learner as the paper book (trees and ridge, all facts and accounts only). -> data/ev.parquet: one row a report with time, scores s (day), g (21 sessions, review_us_dead), z (both)"""
import sys, time, numpy as np, pandas as pd, warnings; from pathlib import Path
from scipy.stats import norm
warnings.simplefilter("ignore"); sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; RS = H.parents[1]; sys.path.insert(0, str(RS / "round20/us_fundamentals")); import gbm
W = RS / "round22/review_us_dead/data"; days = np.load(RS / "round19/us_factory/data/meta.npz")["days"]; T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
q = np.load(RS / "round21/review_filing_drift_2/data/ev.npz"); iwo = q["iwo"].astype("f8")
E = pd.read_parquet(W / "E_new.parquet"); X = np.load(W / "X_new.npy"); nm = [str(x) for x in np.load(W / "names.npy")]; a = E.a.values; n = len(E); e0 = E.e0.values
et = pd.read_parquet(W / "times.parquet").et; E["et"] = pd.to_datetime(et.values[E.row.values]); print("rows", n, "with a time", E.et.notna().sum())
r1 = np.where(np.isfinite(E.eo) & (e0 > 0), 1 / E.eo - 1, np.nan); r1 = np.where((r1 > -.8) & (r1 < 2), r1, np.nan); x = r1 - (1 / iwo[np.maximum(e0, 0)] - 1); E["r1"] = r1; E["x1"] = x
t = norm.ppf((pd.Series(x).groupby(a // 63).rank(pct=True) - .001).clip(.002, .998).values); Y = yr[np.minimum(a + 1, T - 1)]; t0 = time.time(); zz = lambda b_: np.where(b_ > 0, (b_.astype("f4") - 16) / 16, 0).T; hs = E.hsc.values; out = {}
def rel(p, a):
    o = np.full(len(p), np.nan, "f4"); s = np.argsort(a, kind="stable"); A, Q = a[s], p[s]
    for d in np.unique(A[np.isfinite(Q)]):
        i, h = np.searchsorted(A, d - 250), np.searchsorted(A, d); w = np.sort(Q[i:h][np.isfinite(Q[i:h])]); c = slice(h, np.searchsorted(A, d, side="right"))
        if len(w) > 800: o[s[c]] = np.searchsorted(w, Q[c]) / len(w)
    return o
for fs in ("all", "acct"):
    k = [u for u, c in enumerate(nm) if c not in ("m_turn", "m_r1") and (fs == "all" or c[:2] in ("f_", "v_") or c == "m_mc")]; pg, pr = np.full(n, np.nan, "f4"), np.full(n, np.nan, "f4")
    for yy in range(2013, 2027):
        te = np.flatnonzero(Y == yy); f = np.searchsorted(yr, yy); tr = np.flatnonzero((np.maximum(a + 2, e0 + 1) < f) & np.isfinite(t) & (hs < .02))
        B, Ed = gbm.bins(X[tr][:, k]); bt = gbm.bins(X[te][:, k], Ed)[0]; pg[te] = np.mean([gbm.predict(bt, gbm.fit(B, t[tr].astype("f4"), seed=s)) for s in (1, 2, 3)], 0)
        G = np.zeros((len(k), len(k))); v = np.zeros(len(k))
        for c in range(0, len(tr), 40000): A = zz(B[:, c:c + 40000]); G += A.T @ A; v += A.T @ t[tr[c:c + 40000]]
        G /= len(tr); pr[te] = zz(bt) @ np.linalg.solve(G + .1 * np.eye(len(k)) * np.trace(G) / len(k), v / len(tr)); g_ = np.isfinite(t[te])
        print(fs, yy, len(tr), "rank corr", np.round([pd.Series(p[te][g_]).corr(pd.Series(x[te][g_]), method="spearman") for p in (pg, pr)], 3), round(time.time() - t0), "s", flush=True)
    out[fs + "g"], out[fs + "r"] = rel(pg, a), rel(pr, a)
S = np.stack(list(out.values())); E["s"] = rel(np.where(np.isfinite(S).all(0), S.sum(0), np.nan), a); E["g"] = np.load(W / "grand9_new_drop.npy")[:n]; E["z"] = rel((E.s + E.g).values, a); E.to_parquet(H / "data/ev.parquet")
b = (E.mc >= 5e8) & (E.hsc < .005) & (E.px >= 2) & (Y >= 2016)
for c in "sgz": m = b & (E[c] > .95); print(c, "over .95: n", m.sum(), "open to close over IWM %.2f%%" % (100 * E.x1[m].mean()), "| under .5 %.2f%%" % (100 * E.x1[b & (E[c] < .5)].mean()))

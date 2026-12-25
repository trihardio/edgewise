"""Report Day in the account on scores somebody else built: round 22's reviewer trained his own day score and round 21's reviewer his own 21-session score on another table (data of review_us_books_2/rd1.py). Same weights, same auction charge."""
import sys; from rdlib import *
RS = H.parents[1]; RV = RS / "round21/review_filing_drift_2/data"; HB = RS / "round22/review_us_books_2"; sys.path.insert(0, str(HB)); import base as B
def rank250(v, t):
    o = np.full(len(v), np.nan); k = np.flatnonzero(np.isfinite(v)); k = k[np.argsort(t[k], kind="stable")]; tt, vv = t[k], v[k]
    for d in np.unique(tt):
        a_, b_, c_ = np.searchsorted(tt, d - 250), np.searchsorted(tt, d), np.searchsorted(tt, d, side="right"); w = np.sort(vv[a_:b_])
        if len(w) > 500: o[k[b_:c_]] = np.searchsorted(w, vv[b_:c_]) / len(w)
    return o
p, sel, D_ = np.load(RV / "ev.npz"), np.load(RV / "sel.npz"), np.load(HB / "data/day.npz"); u = np.load(RV / "scores.npz")["u"]; f0, e0, eo, j, mc, lp = (p[k][u] for k in ("f0", "e0", "eo", "j", "mc", "lp")); hs = sel["ch"]; ag = B.age(j, f0); g = sel["GR"]; s = rank250(rank250(D_["tree"], f0) + rank250(D_["lin"], f0), f0); zz = rank250(s + g, f0)
ok = (mc >= 5e8) & (hs < .005) & (lp >= 2) & (ag < 3) & (e0 == f0) & np.isfinite(eo) & (f0 < T) & np.isfinite(zz); ok &= yr[np.minimum(f0, T - 1)] >= 2014; S = {k: np.nan_to_num(v) for k, v in dict(z=zz, s=s, g=g).items()}; d = np.minimum(f0, T - 1).astype(int); w = weights(d, ok, S); k = np.flatnonzero(w > 0); k = k[np.argsort(d[k], kind="stable")]; ALL = list(range(54)); Yh = {Y: (0., 0) if Y < 2016 else (1., 2) if Y < 2020 else (1., 0) if Y == 2026 else (1., 3) for Y in range(2014, 2027)}; MG = dict(small=1., eng=.9, rd=.5, short=.3)
print("picks", len(k), "last", days[d[k]].max(), "gross %.2f%%" % (100 * np.average(1 / eo[k] - 1, weights=w[k])))
for c in (1., 2.): a = (d[k], w[k], 1 / eo[k] - 1 - c * .0025, np.zeros(len(k))); show(f"blind scores: Report Day alone, {25 * c:.0f} bps", TB + np.bincount(a[0], a[1] * a[2], T)); show(f"blind scores: Filing Drift + Report Day, x{c:.0f}", run(ALL, 3, hedge=Yh, marg=MG, cost=c, rd=a)[0])

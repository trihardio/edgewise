"""Own book on own scores: the lab's rule as described."""
from book import *; import sys
p, s = np.load("data/ev_p.npz"), np.load("data/scores.npz"); u = s["u"]; t0, e0, j, mc, lp, hs, src = (p[k][u] for k in ("t0", "e0", "j", "mc", "lp", "hs", "src"))
def rank250(v):   # share of the filings of the last 250 sessions (today included) that score lower
    o = np.full(len(v), np.nan); k = np.flatnonzero(np.isfinite(v)); k = k[np.argsort(t0[k], kind="stable")]; tt, vv = t0[k], v[k]
    for d in np.unique(tt):
        a, b, c = np.searchsorted(tt, d - 249), np.searchsorted(tt, d), np.searchsorted(tt, d, side="right"); w = np.sort(vv[a:c])
        if len(w) > 500: o[k[b:c]] = (np.searchsorted(w, vv[b:c]) + np.searchsorted(w, vv[b:c], side="right")) / 2 / len(w)
    return o
nm = [k for k in s.files if k != "u"]; RK = {k: rank250(s[k]) for k in nm}; GR = {"grand": rank250(sum(RK.values())), "acc": rank250(sum(RK[k] for k in nm if k.startswith("acc"))), "all": rank250(sum(RK[k] for k in nm if k.startswith("all"))), "trees": rank250(sum(RK[k] for k in nm if "_t" in k)), "ridge": rank250(sum(RK[k] for k in nm if "_r" in k))}
grp = np.digitize(mc, [1e8, 3e8, 2e9]); y = yr[t0]; med = np.full(len(u), np.nan)   # median half-spread of the size group in the year before
for Y in range(2012, 2027):
    for q in range(4): med[(y == Y) & (grp == q)] = np.nanmedian(hs[(y == Y - 1) & (grp == q)])
ch = np.fmax(hs, med); np.savez("data/grand.npz", u=u, ch=ch, med=med, **GR)
base = (lp >= 2) & (ch < .015) & (e0 >= 0); x = p["x21"][u]; x10, x42 = p["x10"][u], p["x42"][u]
for g in GR:
    for b, (lo, hi) in {"50-300m": (5e7, 3e8), "300m-2bn": (3e8, 2e9)}.items():
        m = base & (mc >= lo) & (mc < hi) & (y >= 2014); q = m & (GR[g] > .98) & np.isfinite(x); w = np.array([x[q & (y == Y)].mean() for Y in range(2014, 2027)]); print(g, b, "n", q.sum(), "over IWM 10/21/42 %", *(round(100 * np.nanmean(v[q]), 2) for v in (x10, x, x42)), "band", round(100 * np.nanmean(x[m]), 2), "t", round(x[q].mean() / x[q].std() * q.sum() ** .5, 2), "years up", (w > 0).sum(), "of 13; cost round trip %", round(200 * (ch[q].mean() + .0005), 2))
if __name__ == "__main__":
    R = panel(); B = {}
    for b, (lo, hi) in {"50-300": (5e7, 3e8), "50-1000": (5e7, 1e9), "300-2000": (3e8, 2e9)}.items():
        for cut in (.97, .98, .99):
            for H in (10, 21, 42):
                q = np.flatnonzero(base & (mc >= lo) & (mc < hi) & (GR["grand"] > cut) & (y >= 2014))
                for n in (10, 20): B[(b, cut, H, n)] = book(R, j[q], e0[q], GR["grand"][q], ch[q] + .0005, H, n)
    K = list(B); M = np.array([B[k][0] for k in K]); f = B[("50-300", .98, 21, 20)]; print("positive", (M[:, yr >= 2014] .sum(1) > 0).sum(), "of", len(K)); show("simple .98 H21 n20 (2014 on)", f[0], a="2014-01-01"); show("simple .98 H21 n20", f[0]); w = np.array([t[1] for t in f[1]]); print("trades", len(w), "win", round((w > 0).mean(), 2), "mean", round(100 * w.mean(), 2), "invested", f[2][yr >= 2014].mean().round(2))
    ch_ = np.zeros(T)
    for Y in range(2016, 2028):
        h = M[:, (yr >= 2014) & (yr < Y)]; sh = h.mean(1) / h.std(1); t = np.argsort(-sh)[:5]; print(Y, [K[k] for k in t])
        if Y < 2027: ch_[yr == Y] = M[t][:, yr == Y].mean(0)
    show("rolling best five", ch_); lab = pd.read_csv("../us_fundamentals/returns_filing_drift.csv"); l = pd.Series(lab.ret.values, pd.to_datetime(lab.date)).reindex(pd.to_datetime(days)).fillna(0).values; show("lab csv", l); m = yr >= 2016; print("daily corr with lab", np.corrcoef(l[m], ch_[m])[0, 1].round(3)); np.savez("data/run1.npz", M=M, K=np.array([str(k) for k in K]), chain=ch_)

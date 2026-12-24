"""The report clock: same-day demeaned hedged return by sessions to the EXPECTED report (last year's date + 252 sessions, known in advance; no pre-announcement bias) and by sessions since the last one; overdue names."""
from lab import *
k = events(); A = np.array(abn()); mc = np.array(MC); p = np.array(P); dv = np.array(np.load(D / "dv20.npy", mmap_mode="r")); w = 5
live = np.zeros((T, N), bool); live[1:] = (mc[:-1] >= 2e9) & (p[:-1] >= 3) & ~(dv[:-1] < 1e7); live &= np.arange(T)[:, None] <= last; live[:250] = False
since = np.full((T, N), 999, "i2"); toe = np.full((T, N), 999, "i2")
for q, g in k.groupby("q"):
    r = np.sort(g.rd.values); i = np.searchsorted(r, np.arange(T), side="right") - 1; since[:, q] = np.where(i >= 0, np.minimum(np.arange(T) - r[np.maximum(i, 0)], 999), 999)
    ex = r + 252; lastrep = r[np.maximum(i, 0)]
    # next expected: first last-year date + 252 that is more than 35 sessions after the last report made
    for a in range(T):
        if i[a] < 0 or not live[a, q]: continue
        j = np.searchsorted(ex, r[i[a]] + 35)
        if j < len(ex): toe[a, q] = np.clip(ex[j] - a, -999, 999)
np.save(D / "since.npy", since); np.save(D / "toe.npy", toe); np.save(D / "live2.npy", live)
for un, u in (("all $2bn+", live), ("Nasdaq", live & nas), ("NYSE", live & ~nas), ("members", live & mem)):
    X = np.where(u, np.clip(A, -.3, .3), np.nan); X = X - np.nanmean(X, 1)[:, None]
    print(un)
    for lab, c, bs in (("to expected (own report not out yet)", toe, [(-30, -11), (-10, -6), (-5, -3), (-2, 0), (1, 3), (4, 6), (7, 10), (11, 15), (16, 25), (26, 45)]), ("since last", since, [(0, 0), (1, 1), (2, 5), (6, 10), (11, 20), (21, 40), (41, 60)])):
        for era in ((2011, 2018), (2019, 2026)):
            m0 = u & np.isin(yr, np.arange(era[0], era[1] + 1))[:, None]; o = []
            for a, b in bs:
                m = m0 & (c >= a) & (c <= b); s = np.where(m, X, np.nan); d = np.nanmean(s, 1); n = m.sum(1); d = d[n >= 5]; o.append("%d..%d %+.1f(%.1f)" % (a, b, 1e4 * np.nanmean(d), np.nanmean(d) / np.nanstd(d) * np.sqrt(np.isfinite(d).sum())))
            print("  ", lab, era, "bps/day:", " ".join(o))

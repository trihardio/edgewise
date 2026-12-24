"""QQQ itself around nights on which heavy members report: share of the index weight that reports, days known weeks ahead. Weight = market value of members the evening before (approximation of the real weight)."""
from lab import *
k = events(); mc = np.nan_to_num(np.array(MC)); W = np.vstack([np.zeros((1, N)), mc[:-1] * mem[1:]]); W /= np.maximum(W.sum(1, keepdims=True), 1); k["w"] = W[k.rd, k.q]; k = k[k.w > 0]; k["t"] = k.rd; s = k.groupby("rd").w.sum().reindex(range(T)).fillna(0).values; ab = k.assign(v=k.w * k.x0).groupby("rd").v.sum().reindex(range(T)).fillna(0).values
print("weight check: names a day", (W > 0).sum(1)[[500, 2000, 3500, T - 1]], "top names last day", [(ys[i], round(W[-1, i], 3)) for i in np.argsort(-W[-1])[:8]])
q = np.array(qqq, float); sp = np.array(spy, float); on = (1 + q) * QO - 1; dayr = 1 / QO - 1; y0 = 2011; g = (yr >= y0)
def st(x, m): v = x[m & g & np.isfinite(x)]; return "%+.1f(%.1f)" % (1e4 * v.mean(), v.mean() / v.std() * np.sqrt(len(v)))
print("all days", st(q, g), "night", st(on, g), "day", st(dayr, g))
for lo, hi in ((.0001, .01), (.01, .03), (.03, .08), (.08, .15), (.15, 1), (.08, 1)):
    m = (s >= lo) & (s < hi); lag = lambda h: np.r_[np.zeros(h, bool), m[:-h]] if h > 0 else np.r_[m[-h:], np.zeros(-h, bool)]
    print(f"share {lo}-{hi}: {int((m & g).sum())} days | before {st(q, lag(-1))} report session {st(q, m)} night {st(on, m)} day {st(dayr, m)} next {st(q, lag(1))} next2 {st(q, lag(2))} | QQQ-SPY {st(q - sp, m)} | late era {st(q, m & (yr >= 2019))}")
# season clock: sessions from the start of each season (first day on which 1% of weight cumulated since the quarter's first month began)
qq = mon // 3; ms = np.array([np.searchsorted(qq, a) for a in range(qq.max() + 1)]); pos = np.arange(T) - ms[qq]
print("QQQ by session of the quarter (5-day blocks)", " ".join(f"{a}:{st(q, (pos >= a) & (pos < a + 5))}" for a in range(0, 63, 5)))
cum_ = np.zeros(T); 
for a in np.unique(qq): i = np.flatnonzero(qq == a); cum_[i] = np.cumsum(s[i]) - s[i]
for lo, hi in ((0, .001), (.001, .05), (.05, .3), (.3, .6), (.6, .85), (.85, 2)): m = (cum_ >= lo) & (cum_ < hi); print(f"share reported so far {lo}-{hi}: days {int((m & g).sum())} QQQ {st(q, m)} late {st(q, m & (yr >= 2019))} vol {np.sqrt(252) * q[m & g].std():.3f}")
# does the reaction of the heavy reporters carry over
z = np.where(s > .03, ab / np.maximum(s, 1e-9), np.nan)
for lab, m in (("heavy names up 2%+ (hedged)", z > .02), ("between", np.abs(z) <= .02), ("down 2%+", z < -.02)): print(lab, int((m & g).sum()), "same", st(q, m), "next", st(q, np.r_[False, m[:-1]]), "next 2..5", st(pd.Series(q).rolling(4).sum().shift(-5).values / 4, m))

"""Where Report Day earns and where the cost eats it: by spread, size, hour, gap-free groups; weights only from groups that could be named beforehand. And the same for Session Reports."""
from rdlib import *
Rn = np.load(H.parents[1] / "round22/review_us_dead/data/Rs_new.npy", mmap_mode="r"); E = cand(); d0 = E.e0.values; ok = (E.ok & (E.yr >= 2014)).values & (d0 >= 0) & np.isfinite(E.r1.values); d = np.maximum(d0, 0); S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; w = weights(d, ok, S); W = np.where(w > 0, w, 0)
def cell(m, n):
    q = m & (W > 0); x = E.r1.values[q]; ww = W[q]; g = pd.Series(x * ww).groupby(d[q]).sum(); y = E.yr.values[q]; e = y <= 2020; print(f"{n:34s} n {q.sum():5d} gross {100 * np.average(x, weights=ww):+.2f}% (2014-20 {100 * np.average(x[e], weights=ww[e]):+.2f}, 2021 on {100 * np.average(x[~e], weights=ww[~e]):+.2f}) day t {g.mean() / g.std() * len(g) ** .5:.1f} | charged {100 * np.average(2 * E.hsc.values[q] + .002, weights=ww):.2f}%")
for lo, hi in ((0, .0005), (.0005, .001), (.001, .002), (.002, .003), (.003, .005)): cell((E.hsc > lo).values & (E.hsc <= hi).values, f"half-spread {1e4 * lo:.0f}-{1e4 * hi:.0f} bps")
for lo, hi in ((5e8, 1e9), (1e9, 2e9), (2e9, 5e9), (5e9, 1e14)): cell((E.mc >= lo).values & (E.mc < hi).values, f"worth ${lo / 1e9:.1f}bn to {hi / 1e9:.1f}bn")
cell(E.eve.values, "accepted 15:55 to 17:30"); cell(E.late.values, "after 17:30"); cell(~E.eve.values & ~E.late.values, "before 9:00"); cell((W > .06), "weight over 6%"); cell((W > 0) & (W < .03), "weight under 3%")
for a, b in ((-1, .5), (.5, .8), (.8, .9), (.9, .95), (.95, .98), (.98, 1)): q = ok & (S["z"] > a) & (S["z"] <= b); print(f"z {a}-{b}: n {q.sum()} gross {100 * E.r1.values[q].mean():+.2f}")
A = {}
for nm, f in (("base", np.ones(len(E), bool)), ("half-spread under 30 bps", (E.hsc < .003).values), ("half-spread under 20 bps", (E.hsc < .002).values), ("half-spread under 15 bps", (E.hsc < .0015).values), ("over $1bn", (E.mc >= 1e9).values)):
    v = weights(d, ok & f, S)
    for c, sl, l in ((1., .001, "spread both ways + 20 bps"), (.5, .001, "half of it"), (2., .001, "twice")): r = TB + np.bincount(d[v > 0], (v * np.nan_to_num(opening(E, c, sl)))[v > 0], T); show(f"{nm}, {l}", r)
for cuts in ((.95, .98), (.98,), (.95,), (.90,)): v = weights(d, ok, S, cuts=cuts); show(f"cuts {cuts}", TB + np.bincount(d[v > 0], (v * np.nan_to_num(opening(E)))[v > 0], T))

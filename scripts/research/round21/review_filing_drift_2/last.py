"""How dear may the open be, how big a slot fits, the untouched season on both scores, one session late."""
from attack import *
z = np.load("data/attack.npz"); G2 = z["G"]; L2 = {k[2:]: z[k] for k in z.files if k.startswith("L_")}; j = L2["j"].astype(int); i, eo = tab(L2, G2); b = (L2["px"] >= 2) & (L2["hs"] < .015) & (i >= 0)
go("three half-spreads at the open", L2, G2, oc=3.); go("four", L2, G2, oc=4.)
i1 = np.minimum(i + 1, T - 1); P_ = np.isfinite(P[i1, j]); go("one session late, at the close", L2, G2, fill=(np.where(P_ & (i >= 0) & (i + 1 < T), i1, -1), np.full(len(i), np.nan)))
k = np.flatnonzero(b & (G2 > .97) & (L2["mc"] >= 5e7) & (L2["mc"] < 3e8) & (yr[np.maximum(i, 0)] >= 2016)); dv = z["dv"][k]; print("dollars a day of the picks, 10/25/50/75%", np.nanquantile(dv, [.1, .25, .5, .75]).round(-3), "half-spread mean", L2["hs"][k].mean().round(4)); o = np.array([O[x, y] for x, y in zip(i[k], j[k])])
LI = np.r_[0, np.cumsum(np.log1p(iwm))]
def seas(nm, i, eo, j, k):
    e = np.minimum(i[k] + 21, T - 1); f = np.array([np.prod(1 + R[p + 1:q + 1, n]) for p, q, n in zip(i[k], e, j[k])]) * np.where(np.isfinite(eo[k]), 1 / eo[k], 1) - np.exp(LI[e + 1] - LI[i[k] + 1]); print(nm, "October to December 2026, $50-300m over .97:", len(k), "over IWM in up to 21 sessions", (100 * f.mean()).round(1), "t", (f.mean() / f.std() * len(f) ** .5).round(1), "median", (100 * np.median(f)).round(1))
s0 = np.searchsorted(days, np.datetime64("2026-10-01")); seas("lab's scores", i, eo, j, k[(i[k] >= s0)])
p, s, sel = np.load("data/ev.npz"), np.load("data/scores.npz"), np.load("data/sel.npz"); u = s["u"]; k = np.flatnonzero(sel["base"] & (sel["GR"] > .97) & (p["mc"][u] >= 5e7) & (p["mc"][u] < 3e8) & (p["e0"][u] >= s0) & (p["e0"][u] < T - 1)); seas("my scores", p["e0"][u], p["eo"][u], p["j"][u], k)
seas("my scores, round 20's fill", sel["e20"], np.full(len(u), np.nan), p["j"][u], k[(sel["e20"][k] > 0)])
r, h = z["r"], z["h"]; m = yr >= 2016; rng = np.random.default_rng(1)
for nm, x in (("plain", r[m]), ("hedged", h[m])):
    B_ = [x[(rng.integers(0, len(x), len(x) // 21 + 1)[:, None] + np.arange(21)).ravel() % len(x)][:len(x)] for _ in range(1000)]; q = np.array([(1 - (c := np.cumprod(1 + v)) / np.maximum.accumulate(c)).max() for v in B_]); g = np.array([np.prod(1 + v) ** (252 / len(v)) - 1 for v in B_]); print(nm, "resampled: a year 5/50/95%", np.quantile(g, [.05, .5, .95]).round(3), "worst fall 50/95%", np.quantile(q, [.5, .95]).round(2))
my = np.load("data/run1.npz"); print("corr of my rebuild with the lab's file: plain", np.corrcoef(my["r"][m], r[m])[0, 1].round(2), "hedged", np.corrcoef(my["h"][m], h[m])[0, 1].round(2))

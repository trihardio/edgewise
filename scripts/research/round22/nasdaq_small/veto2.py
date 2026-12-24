"""The sink score as a veto on running books: latest rank of the company in the 63 sessions before the buy. Filing Drift's picks (first auction) and the Insider Scorecard's best 10%"""
from book22 import *
e = pd.read_parquet(W / "k8_tab.parquet", columns=["j", "k"]); r = np.load(W / f"ml_{sys.argv[1]}.npz")["all_mix"]; ok = np.isfinite(r); key = (e.j.values.astype("i8") * 10000 + e.k.values)[ok]; o = np.argsort(key); key, rv = key[o], r[ok][o]
def last(j, k, w=63):
    q = np.asarray(j, "i8") * 10000 + np.asarray(k); i = np.searchsorted(key, q, side="right") - 1; g = (i >= 0) & (q - key[np.maximum(i, 0)] < w); return np.where(g, rv[np.maximum(i, 0)], np.nan)
z = np.load(W / "fd.npz"); s = z["a"].astype(int) + 1; m = (z["g"] > .97) & (z["mc"] >= 5e7) & (z["mc"] < 3e8) & (z["hs"] < .015) & (z["px"] >= 2) & (yr[np.minimum(s, T - 1)] >= 2016) & np.isfinite(z["y21"]); x = last(z["j"][m], s[m] - 1); y, k = z["y21"][m], s[m]
print("Filing Drift picks", m.sum()); B_ = ((0, .1), (.1, .3), (.3, .6), (.6, .9), (.9, 1.01))
for a, b in B_: u = (x >= a) & (x < b); print(f"  sink rank {a}-{b} n{u.sum()}", "21 sessions %.1f (t %.1f)" % tuple(np.array(cm(y[u], k[u])[:2]) * [100, 1]))
u = np.isnan(x); print("  no 8-K score", u.sum(), np.round(100 * y[u].mean(), 1))
f = pd.read_parquet(F19 / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 5e4) & (f.mc < 5e9) & (f.nod >= 1)]; Q = np.load(F19 / "Q.npz"); print("insider events", len(f), Q["5"].shape)
f = f.assign(q=Q["5"], q10=Q["10"]); f["x_"] = last(f.j, f.k - 1); np.save(W / "ins_sink.npy", f.x_.values); f = f[(f.y >= 2016)]
for h, c in ((5, "q"), (10, "q10")):
    t = f[f[c] >= .9]; print(f"Insider Scorecard best 10%, {h} sessions, n {len(t)}, mean {100*t[f'a{h}'].mean():.2f}")
    for a, b in B_: u = t[(t.x_ >= a) & (t.x_ < b)]; print(f"  sink rank {a}-{b} n{len(u)}", "%.2f (t %.1f)" % tuple(np.array(cm(u[f"a{h}"], u.k)[:2]) * [100, 1]))

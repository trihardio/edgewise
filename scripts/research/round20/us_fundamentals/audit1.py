"""Audit of the filing-day book: biggest trades, dependence on them, price source, fill delay, open fills, price floor, costs."""
from evbook import *
p = np.load(D / "evm.npz"); ra, rf = rel(p["all21"]), rel(p["acct21"]); mx = rel(np.where(np.isfinite(ra) & np.isfinite(rf), np.nan_to_num(ra) + np.nan_to_num(rf), np.nan)); np.savez(D / "rel1.npz", ra=ra, rf=rf, mx=mx)
base = (mx > .99) & (mc >= 5e7) & (mc < 3e8) & (hs < .015) & (px >= 2); K = np.flatnonzero(base); r, inv, tr = book(K, mx, 21, 10, idle=tbill()); pr("base", r, inv, tr); z = sorted(tr, key=lambda x: -x[3])
for i, t0, t1, g in z[:12] + z[-6:]: q = j[i]; x = np.array(arr("P")[t0 - 2:t1 + 1, q]); print(ciks[q], YS[q], "src", SRC[q], "filed", days[a[i]], "in", days[t0], f"{g * 100:.0f}%", "mc $m", round(mc[i] / 1e6), "hs%", round(hs[i] * 100, 2), "dv $k", round(dv[i] / 1e3) if np.isfinite(dv[i]) else "-", "px", " ".join(f"{v:.2f}" for v in x[[0, 1, 2, 3, 7, 12, 17, -1]] if 1))
g = np.array([x[3] for x in tr]); print("trades sum", g.sum().round(2), "without best 10", np.sort(g)[:-10].sum().round(2), "without best 25", np.sort(g)[:-25].sum().round(2), "median", np.median(g).round(4))
for nm_, k in (("Yahoo only", SRC[j] == 1), ("dead only", SRC[j] == 0), ("px>=5", px >= 5), ("dv>=1m", dv >= 1e6), ("dv>=250k", dv >= 2.5e5), ("hs<0.7%", hs < .007)): pr(nm_, *book(np.flatnonzero(base & k), mx, 21, 10, idle=tbill()))
pr("2x costs", *book(K, mx, 21, 10, cost=2, idle=tbill())); pr("SPY idle", *book(K, mx, 21, 10, idle=etf("SPY")))
a0 = a.copy()
for s in (1, 2, 5, 21): a[:] = a0 + s; pr(f"bought {s} sessions later", *book(K, mx, 21, 10, idle=tbill()))
a[:] = a0
# the entry open instead of the close: O = open/close - 1 factor of the entry session (Yahoo names only)
O = arr("O"); f = np.array([O[a[i] + 1, j[i]] if a[i] + 1 < T else np.nan for i in K], "f8"); print("open against close on the entry day, mean of -O", np.nanmean(-f).round(4), "median", np.nanmedian(-f).round(4), "n", np.isfinite(f).sum(), "O sample", f[:6].round(4))
# reaction sessions around the filing, mean over IWM
I = etf("IWM"); ii = K; ex = {s: np.mean([rcol(j[i])[a[i] + s] - I[a[i] + s] for i in ii if a[i] + s < T - 1]) * 100 for s in range(-5, 30)}; print("mean excess % by session after the filing (0 = filing day)", {k: round(float(v), 2) for k, v in ex.items()})
# placebo: same calendar, same band and spread filter, random picks
rng = np.random.default_rng(3); pool = np.flatnonzero((mc >= 5e7) & (mc < 3e8) & (hs < .015) & (px >= 2) & np.isfinite(mx)); sz = pd.Series(1, index=a[K]).groupby(level=0).size(); out = []
sd = X[:, list(nm).index("m_sd60")]; vq = pd.Series(sd).rank(pct=True).values
def rnd(match):
    ks = []
    for x, c in sz.items():
        q = pool[(a[pool] >= x - 2) & (a[pool] <= x + 2)]
        if match: q = q[vq[q] > .6]
        if len(q): ks += list(rng.choice(q, min(c, len(q)), replace=False))
    return np.array(ks)
for m_ in (0, 1): c_ = [st(book(rnd(m_), rng.random(len(a)), 21, 10, idle=tbill())[0]) for _ in range(40)]; v = np.array([s["cagr"] for s in c_]); h = np.array([s["sh"] for s in c_]); print("random filings, same dates and band", "high volatility half" if m_ else "", "CAGR mean", v.mean().round(1), "5-95%", np.quantile(v, [.05, .95]).round(1), "max", v.max().round(1), "sharpe max", h.max().round(2))

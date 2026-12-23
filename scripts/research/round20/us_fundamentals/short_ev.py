"""The other end of the same score: short the worst filings, hedge with IWM, borrow at us_text's calibrated fee (fee3.npy: 1.5 to 3 x the IBKR model fee). Monthly-style cohorts through the daily book with negated returns."""
from final import *
FE = np.load(ME.parent / "us_text/data/fee3.npy", mmap_mode="r"); fee = np.array([FE[x, q] for x, q in zip(a, j)], "f8"); print("fee a year of the worst 2%, $50-300m: median", np.nanmedian(fee[(GR < .02) & (mc < 3e8)]).round(3), "$300m-2b", np.nanmedian(fee[(GR < .02) & (mc >= 3e8) & (mc < 2e9)]).round(3))
BM = {"50-300m": (5e7, 3e8), "300m-2b": (3e8, 2e9), "50m-2b": (5e7, 2e9), "300m+": (3e8, 1e15)}; Iw = IWM_
def sbook(k, sc, H, n, cost=1., feecap=9., hedge=True, comm=.0005):
    """short 1/n of equity a name, long IWM for the same amount; no margin interest earned; a name can cost at most what it runs to"""
    by = {}; pos = {}; R_ = np.zeros(T); tr = []
    for i in k: by.setdefault(int(a[i]) + 1, []).append(i)
    for t in range(int(np.searchsorted(yr, 2014)), T):
        r = 0.
        for q in list(pos):
            p = pos[q]; g = rcol(q)[t]; r += -p["w"] * g + (p["h"] * Iw[t] if hedge else 0) - p["w"] * p["f"] / 252; p["w"] *= 1 + g; p["h"] *= 1 + Iw[t]; p["pl"] += -p["w"] / (1 + g) * g + (p["h"] / (1 + Iw[t]) * Iw[t] if hedge else 0) - p["w"] * p["f"] / 252
            if t >= p["x"] or t > LAST[q]: c = (p["w"] * (hsc[p["i"]] + comm) + p["h"] * .0002) * cost if t <= LAST[q] else 0.; r -= c; tr.append((p["i"], p["t"], t, (p["pl"] - c - p["c"]) * n)); del pos[q]
        for i in sorted(by.get(t, []), key=lambda i: sc[i]):
            q = int(j[i])
            if q in pos or len(pos) >= n or t >= LAST[q] or not fee[i] < feecap: continue
            w = 1 / n; c = w * (hsc[i] + comm + .0002) * cost; r -= c; pos[q] = dict(w=w, h=w if hedge else 0, i=i, t=t, x=t + H, f=fee[i], pl=0., c=c)
        R_[t] = r + tbill()[t]
    return R_, np.zeros(T), tr
if __name__ == "__main__":
    G, nm_ = [], []
    for bn, (lo, hi) in BM.items():
        for th in (.01, .03):
            for cap in (.05, 1.):
                k = np.flatnonzero((GR < th) & (mc >= lo) & (mc < hi) & (px >= 3) & (hsc < .02))
                for H in (21, 63):
                    r, inv, tr = sbook(k, GR, H, 20, feecap=cap); G.append(r); nm_.append(f"S {bn} <{th} fee<{cap} H{H}"); pr(nm_[-1], r, inv, tr, d0)
    np.savez(D / "short_grid.npz", G=np.array(G), names=np.array(nm_)); r, ch = roll(np.array(G), nm_, "sh", 3); full(r, "short chain"); L_ = pd.read_csv(ME / "returns_filing_drift.csv").ret.values; both = np.zeros(T); both[d0:] = L_ + r[d0:] - tbill()[d0:]; full(both, "Filing Drift + short chain"); print("corr", np.corrcoef(L_, r[d0:])[0, 1].round(2))

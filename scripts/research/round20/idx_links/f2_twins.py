"""Twin catch-up, sharper: the partner jumped, the stock did not. One event a stock at a time. Net of real costs, market removed and not removed."""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "br", "tick")); idx, U = p["idx"], p["U"]; T, N = U.shape; z = np.load(D / "twin.npz"); TW, CR = z["TW"], z["CR"]; lg = np.log(p["Cf"]); ii = np.arange(T)[:, None]; cost = .004 + 2 * p["tick"]
raw = {h: np.clip(fwd(p, h), -.8, 1.5) for h in (5, 10, 20)}; F = {h: exc(p, raw[h]) for h in raw}; mm = {w: np.vstack([np.full((w, N), np.nan), lg[w:] - lg[:-w]]) for w in (3, 5, 10, 20)}; g = (p["br"] > .4)[:, None]; n = 0
hold = np.where((TW >= 0) & (np.take_along_axis(TW, np.maximum(TW, 0).astype(int), 1) == np.arange(N)), True, False)          # partners that chose each other
for lo in (.4, .5):
    for w in (3, 5, 10, 20):
        for up in (.10, .15, .25):
            tw = np.where(TW >= 0, mm[w][ii, np.maximum(TW, 0)], np.nan); m = mm[w]
            for lab, extra in (("", True), ("mutual", hold), ("gate", g)):
                s = U & (CR > lo) & (tw > up) & (m < up / 3) & (m > -.05) & extra; o = []; n += 1
                for h in (5, 10, 20):
                    last = np.full(N, -999); k = np.zeros_like(s); q = s & np.isfinite(F[h])
                    for t in np.where(q.any(1))[0]: j = np.where(q[t] & (t - last >= h))[0]; k[t, j] = True; last[j] = t
                    x = F[h][k]; 
                    if len(x) < 30: continue
                    y = np.asarray(idx.year[np.where(k)[0]]); mt = pd.Series(x).groupby(np.asarray(idx.to_period("M")[np.where(k)[0]])).mean(); yr = pd.Series(x).groupby(y).mean(); o.append(f"h{h} n{len(x)} {100 * x.mean():+.1f} med {100 * np.median(x):+.1f} t{mt.mean() / mt.std() * len(mt) ** .5:+.1f} y+{(yr > 0).sum()}/{len(yr)} abs {100 * raw[h][k].mean():+.1f} c{100 * cost[k].mean():.1f} new {100 * x[y >= 2018].mean():+.1f}")
                print(f"c{lo} w{w} up{up:.2f} {lab:<6}", " | ".join(o), flush=True)
log("f2_twins", n, "partner jumped, stock did not")

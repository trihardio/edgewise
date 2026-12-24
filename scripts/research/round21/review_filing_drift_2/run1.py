"""Blind rebuild: the described rule on my own scores, first auction against round 20's fill, then the hedge."""
from book import *; import sys
p, s = np.load("data/ev.npz"), np.load("data/scores.npz"); u = s["u"]; g = lambda k: p[k][u]
t0, f0, e0, eo, j, mc, lp, hs, gap, early = (g(k) for k in ("t0", "f0", "e0", "eo", "j", "mc", "lp", "hs", "gap", "early")); iwm, spy = p["iwm"], p["spy"]
nm = [k for k in s.files if k != "u"]; GR = rank250(sum(rank250(s[k], f0) for k in nm), f0)
grp = np.digitize(mc, [1e8, 3e8, 2e9]); y = yr[t0]; med = np.full(len(u), np.nan)
for Y in range(2012, 2027):
    for q in range(4): med[(y == Y) & (grp == q)] = np.nanmedian(hs[(y == Y - 1) & (grp == q)])
ch = np.fmax(hs, med); base = (lp >= 2) & (ch < .015) & (e0 >= 0) & (y >= 2013) & np.isfinite(GR)
P = np.load(R19 / "P.npy", mmap_mode="r"); a = np.load("../../round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True); d = pd.to_datetime(a["ta"][p["ix"][u]], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).values.astype("datetime64[D]"); o20 = np.searchsorted(days, d) + 1; e20 = np.full(len(u), -1)
for b_ in (3, 2, 1, 0): i = np.minimum(o20 + b_, T - 1); e20 = np.where(np.isfinite(P[i, j]) & (o20 + b_ < T), i, e20)
np.savez("data/sel.npz", GR=GR, ch=ch, base=base, e20=e20)
if __name__ == "__main__":
    q = base & (GR > .98) & (mc >= 5e7) & (mc < 2e9); print("picks", q.sum(), "at open", np.isfinite(eo[q]).mean().round(2), "waited", (e0[q] > f0[q]).mean().round(3), "Yahoo", (SRC[j[q]] == 1).mean().round(2))
    R = panel(); M, I, TR = grid(R, j, e0, eo, GR, ch + .0005, mc, base); C = pick(M); r = chain(M, C); inv = np.zeros(T)
    for Y in C: inv[yr == Y] = I[C[Y]][:, yr == Y].mean(0)
    v14 = np.zeros(T); v14[:] = inv; m = (yr >= 2014) & (yr < 2016); v14[m] = I[SIMPLE][m]
    show("mine, first auction", r); show("  simple form", M[SIMPLE]); w = np.array([t[1] for t in TR[SIMPLE]]); print("  trades", len(w), "win", (w > 0).mean().round(2), "mean", w.mean().round(3), "median", np.median(w).round(3)); print("  chosen", {Y: [VER[k] for k in C[Y]][:2] for Y in (2016, 2020, 2023, 2026)})
    M2, _, _ = grid(R, j, e20, np.full(len(u), np.nan), GR, ch + .0005, mc, base & (e20 >= 0)); r2 = chain(M2); show("mine, same picks, round 20 fill", r2)
    x = (r - r2)[yr >= 2016]; print("difference t", (x.mean() / x.std() * len(x) ** .5).round(2), "a year", (x.mean() * 252 * 100).round(1))
    M3, _, _ = grid(R, j, e0, eo, GR, 2 * (ch + .0005), mc, base); show("2x costs", chain(M3))
    r0 = r.copy(); r0[yr == 2015] = M[SIMPLE][yr == 2015]; h, HC, B = hedge_chain(r0, v14, iwm, spy); show("hedged", h); print({Y: HN[k] for Y, k in HC.items()})
    for k in range(11): show("   " + HN[k], B[k])
    show("IWM", iwm); show("SPY", spy); np.savez("data/run1.npz", r=r, r2=r2, h=h, M=M, I=I, inv=v14)

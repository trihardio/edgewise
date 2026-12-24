"""The claimed version (next close) put beside Filing Drift in one account at equal swings; checks by era and by halves of the companies; writes the returns files"""
from checks import fdc
from fills import *
from onepot import pot
z = np.load(W / "fill_next_jr1.0.npz"); x, i = z["x"], z["i"]; q = np.load(W / "fill_same_lag.npz"); x2, i2 = q["x"], q["i"]; g = np.load(RS / "round21/filing_drift_2/data/grid_qo_print.npz"); F, fi, FH = fdc["fast"], np.nan_to_num(g["inv"].astype("f8")), fdc["fast_hedged"]; print("======")
def cmp(nm, x, i):
    p, t = pot(x, i, F, fi); p[:a6] = 0; h = p - t * IWM - .00005 * np.abs(np.diff(t, prepend=0)) - t * .005 / 252; mine = F - np.r_[0, fi[:-1]] * IWM - .00005 * np.abs(np.diff(np.r_[0, fi[:-1]], prepend=0)) - np.r_[0, fi[:-1]] * .005 / 252; line(f"one pot, {nm}", p, t); line("  hedged in full", h); line("  Filing Drift hedged in full", mine); k = mine[a6:].std() / h[a6:].std(); e_ = TB + (h - TB) * k; line("  pot at Filing Drift's swings", e_); d = (e_ - mine)[a6:]; print("     adds %.1f points a year (t %.1f), years better %d of 11" % (25200 * d.mean(), d.mean() / d.std() * len(d) ** .5, sum(np.prod(1 + e_[yr == y]) > np.prod(1 + mine[yr == y]) for y in range(2016, 2027)))); return p, h
p, h = cmp("next close", x, i); cmp("same-day close", x2, i2)
e, r = fill("next"); c = {y: z["c"][y - 2016] for y in range(2016, 2027)}; only = set(z["c"].ravel())
for nm, m in (("even companies", 0), ("odd companies", 1)): G, I_, _ = grid(e[e.j % 2 == m], r[r.j % 2 == m], only); y, w, _ = roll(G, I_, ch=c); line(nm, y, w); line("  hedged", hedged(y, w))
k8 = pd.read_parquet(W / "k8_tab.parquet", columns=["j", "k", "ent", "io", "p0", "mc", "day0", "i2.02", "x21", "x42", "y"]); u = k8[(k8["i2.02"] == 1) & (k8.day0 > .05) & (k8.mc < 3e8) & (k8.p0 >= 2)]; print("jumps without ranking, 42 sessions minus IWM by year:", " ".join(f"{y}:{100*v.x42.clip(-1,3).mean():.1f}({len(v)})" for y, v in u.groupby("y"))); v = k8[(k8["i2.02"] == 1) & (k8.mc < 3e8) & (k8.p0 >= 2) & (k8.day0 < -.05)]; print("falls over 5%:", " ".join(f"{y}:{100*a.x42.clip(-1,3).mean():.1f}" for y, a in v.groupby("y")))
d1_ = days[a6:]
for n, s in (("overlooked_results", x), ("overlooked_results_hedged", hedged(x, i)), ("overlooked_results_same_day_close", x2), ("overlooked_results_same_day_close_hedged", hedged(x2, i2)), ("one_pot_filing_drift_overlooked_hedged", h)): pd.DataFrame({"date": d1_, "ret": s[a6:].round(7)}).to_csv(ME / f"returns_{n}.csv", index=False)
print("files", len(d1_), "days", d1_[0], d1_[-1])

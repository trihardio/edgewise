"""Strongest Few held all the time, with Nasdaq futures sold at every open and bought back at every close. The hedge size is the account's own index beta over 126 sessions, known the evening before. QQQ stands in for the futures; its cost is given in hundredths of a percent a side."""
from book import *
u = np.load(D.parents[2] / "round19/rescue_stocks/data/us.npz"); ud = pd.Index(pd.to_datetime(u["day"]).values.astype("datetime64[D]")).get_indexer(days); sy = list(u["sym"].astype(str)); QO, QC = (u[k][:, sy.index("QQQ")].astype("f8")[ud] for k in ("O", "C")); qd = QC / QO - 1; qn = (1 + qqq) / (1 + qd) - 1; print("QQQ opens that copy the close:", int((np.abs(qd) < 1e-9).sum()), "days missing", int((~np.isfinite(qd)).sum())); qd = np.nan_to_num(qd)
W = np.load(D / "final_D.npz")["W"]; W2 = np.load(D / "final_D.npz")["W2"]; B = np.clip(np.nan_to_num(F("beta"), nan=1.), .3, 2.5); hb = np.r_[0, (W * B).sum(1)[:-1]]
def hedge(r, h, bp): return r - h * qd - 2 * h * bp / 1e4
a, b = span(2014, 2026)
for nm, x in (("QQQ night", qn), ("QQQ day", qd)): print(nm, {y: round(100 * (np.prod(1 + x[yr == y]) - 1)) for y in range(2014, 2027)}, "a year %.1f sharpe %.2f" % (25200 * x[a:b].mean(), x[a:b].mean() / x[a:b].std() * 252 ** .5))
r, _, _ = trade(W); line("QQQ", qqq); line("QQQ, day hedged (1bp)", hedge(qqq, 1., 1)); line("Strongest Few", r); print("average hedge", hb[a:b].mean().round(2))
for bp in (0, 1, 2, 5):
    line(f"day hedge at its beta, {bp} bp a side", hedge(r, hb, bp))
for k in (.5, 1., 1.5): line(f"day hedge fixed {k}, 1 bp", hedge(r, np.full(T, k), 1))
x = hedge(r, hb, 1); print(years(x, 2014)); print("plain", years(r, 2014)); print("t of the change, daily", round(((x - r)[a:b].mean() - 0) / (x - r)[a:b].std() * (b - a) ** .5, 2), "risk now", round(x[a:b].std() / r[a:b].std(), 2))
# is it the leaders or the index? the leaders' day move after the hedge, by year
hh = np.vstack([np.zeros((2, K)), W[:-2]]); o = z["O"].astype("f8"); ok = np.isfinite(o) & (o > .5) & (o < 2); dy = np.where(ok, 1 / np.where(ok, o, 1) - 1, 0); on = np.where(ok, (1 + R) * np.where(ok, o, 1) - 1, 0); D_, N_ = (hh * dy).sum(1), (hh * on).sum(1); bt = np.r_[0, hb[:-1]]
print("leaders' day less hedge by year", {y: round(100 * (D_ - bt * qd)[yr == y].sum()) for y in range(2014, 2027)}); print("leaders' night less beta night", {y: round(100 * (N_ - bt * qn)[yr == y].sum()) for y in range(2014, 2027)})
print("random names: night, day a year"); rng = np.random.default_rng(0)
for i in range(4): S = np.repeat(rng.random((T // 63 + 1, K)), 63, 0)[:T]; w = target(S, 3, 21, 9, "scap", start=2013); h2 = np.vstack([np.zeros((2, K)), w[:-2]]); print("  ", round(25200 * (h2 * on).sum(1)[a:b].mean(), 1), round(25200 * (h2 * dy).sum(1)[a:b].mean(), 1))
log("day hedge", 7, "beta or fixed size, four costs", "see NOTES")

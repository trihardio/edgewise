"""Fix Clock at 3x the US money: the series handed in (0.5 bp a trading day dearer than its review), its statistics, the luck of its days, and whether the margin is there in the evening."""
from over import *
from auc2 import st, yrs
import o3
f1, f2, _ = o3.bk(3., .5)(None, 0, 0, 0); r = o3.fx; e = pd.Series(1., r.index)
full = 3 * (o3.fx - o3.n * .5e-4); full2 = full - 3 * o3.n * o3.x2 / 261 * len(o3.fx) / o3.n.sum(); full.rename("ret").rename_axis("date").to_csv(H / "returns_fix_clock_3x_us_money.csv")
S = lambda q: f"{100 * ((1 + q).prod() ** (261 / len(q)) - 1):.2f}% SR {q.mean() / q.std() * 261 ** .5:.2f} dd {100 * ((1 + q).cumprod() / (1 + q).cumprod().cummax() - 1).min():.1f}"
t = full[full != 0]; w, m = t.groupby(t.index.to_period("W")).sum(), t.groupby(t.index.to_period("M")).sum()
print("3x", S(full), "| 1x", S(o3.fx), "| 1x dearer", S(full / 3), "| 2x costs", S(full2), "| since 2017", S(full["2017":]), "| 2023-26", S(full["2023":])); print(yrs(full)); print(" ".join(f"{y} {100 * ((1 + g).prod() - 1):.1f}" for y, g in full.groupby(full.index.year)))
print(f"days {len(t)}, win {100 * (t > 0).mean():.1f}%, green weeks {100 * (w > 0).mean():.0f}% months {100 * (m > 0).mean():.0f}%, worst day {100 * t.min():.1f}% of the US money, {100 * .372 * t.min():.1f}% of the account, on {t.idxmin().date()}"); b = full.groupby(full.index.year).sum().idxmax(); print("without", b, S(full[full.index.year != b]), "t", round(full.mean() / full.std() * len(full) ** .5, 1))
W = world(0)
for a in ("steady", "aggressive", "moonshot"): c, fc, fu = ACC[a]; fr = free(W[0], c, fc, fu, night=True)["2022":"2026-12-22"]; print(a, "evenings with room for 3x at 3% / 5% / 8% currency margin and 8% cushion:", [round(100 * float((fr >= 3 * q + .08).mean()), 1) for q in (.03, .05, .08)], "least free", round(float(fr.min()), 2))
us = (W[0]["engineA"].reindex(full.index).fillna(0) * .22 + W[0]["desk_new"].reindex(full.index).fillna(0) * .78)["2022":]; print("correlation with the US money's days since 2022", round(float(np.corrcoef(us, full["2022":])[0, 1]), 2))

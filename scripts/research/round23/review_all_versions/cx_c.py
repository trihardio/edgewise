"""Does the gain of five over one hang on a few days, and does it survive another yearly pick day?"""
from cx_a import *
f = pd.read_csv(HERE / "data/cx_a.csv", index_col=0, parse_dates=True); d = f.five - f.live
print("largest days of the difference, points:", {str(k.date()): round(100 * v, 2) for k, v in d.reindex(d.abs().nlargest(12).index).items()})
for n in (5, 10, 20): print("without its best", n, "days:", round(d.drop(d.nlargest(n).index).sum() * 36500 / len(d), 2), "| without best and worst", n, ":", round(d.drop(d.nlargest(n).index).drop(d.nsmallest(n).index).sum() * 36500 / len(d), 2))
print("months of the difference above zero", round((d.resample("ME").sum() > 0).mean(), 2)); g = []
for m in range(1, 13):
    cut = [pd.Timestamp(f"{y}-{m:02d}-01", tz="UTC") for y in range(2020, 2027)]; rk = {c: list(G[G.index < c].sub(tb[G.index < c], axis=0).mean().sort_values(ascending=False, kind="stable").index) for c in cut if c > pd.Timestamp("2020-06-01", tz="UTC")}
    ks = sorted(rk); at = lambda n: (lambda t: rk[max([k for k in ks if k <= t], default=ks[0])][:n])
    a, b = account(at(5), "2021-01-01"), account(at(1), "2021-01-01"); q = a - b; g.append(q.mean() * 36500); print("pick on the 1st of month", m, "five", stats(a)["cagr"], stats(a)["dd"], "one", stats(b)["cagr"], stats(b)["dd"], "gain", round(g[-1], 2), "t", weekly_t(q), flush=True)
print("mean gain over the 12 pick days", round(np.mean(g), 2), "worst", round(min(g), 2))

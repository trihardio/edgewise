"""Scout round 8: refinement of div_causal.py. Keep only symbols whose last two cum dates were a year apart (+-7 days) so the next
cum date is predictable, and split by the prior-year yield. Entries 2020+ (needs E(t-1) and E(t-2), both from 2018+ data).
Descriptive only (no costs, no stop). Variants: k = 10 and 20 (2) x stable all / stable & prior yield >= 4% (2)."""
import numpy as np, pandas as pd
from div_stats import OUT, load_all

O, C = load_all(); dates = C.index
d = pd.read_csv(OUT / "yf_div_events_2018plus.csv", parse_dates=["ex", "cum"])
d["yld"] = d["div"] / d["cum_close"]; d = d[(d.yld > 0) & (d.yld <= .25)]; d["yr"] = d.cum.dt.year
f = d.sort_values("div", ascending=False).groupby(["sym", "yr"]).head(1).set_index(["sym", "yr"])
rows = []
for (s, yr), r in f.iterrows():
    if (s, yr - 1) not in f.index or (s, yr - 2) not in f.index or s not in C.columns:
        continue
    a, b = f.loc[(s, yr - 1)], f.loc[(s, yr - 2)]
    stable = abs((a.cum - b.cum).days - 365) <= 7
    pred = a.cum + pd.Timedelta(days=364); j = dates.searchsorted(pred)
    if j >= len(dates) - 1: continue
    for k in (10, 20):
        i0 = j - k
        if i0 < 0 or dates[i0 + 1] < pd.Timestamp("2020-01-01"): continue
        e, x = O[s].iloc[i0 + 1], C[s].iloc[j]
        if not (e > 0 and x > 0): continue
        m = ((C.iloc[j] / O.iloc[i0 + 1]) - 1).replace([np.inf, -np.inf], np.nan).drop(labels=[s], errors="ignore").mean()
        rows.append({"s": s, "yr": dates[j].year, "k": k, "stable": stable, "py": a.yld, "ex": x / e - 1 - m, "ret": x / e - 1})
R = pd.DataFrame(rows)
for k in (10, 20):
    for name, g in (("all", R[R.k == k]), ("stable", R[(R.k == k) & R.stable]), ("stable&py>=4%", R[(R.k == k) & R.stable & (R.py >= .04)])):
        print(f"k={k} {name:14s} n={len(g):4d} syms={g.s.nunique():3d} excess mean {g.ex.mean()*100:5.2f}% median {g.ex.median()*100:5.2f}% "
              f">1.2%: {(g.ex>.012).mean()*100:.0f}% | raw ret mean {g.ret.mean()*100:5.2f}%")
g = R[(R.k == 10) & R.stable & (R.py >= .04)]
print("stable&py>=4% k=10 by year (n, mean, median excess %):", {int(y): (len(x), round(x.ex.mean()*100, 2), round(x.ex.median()*100, 2)) for y, x in g.groupby("yr")})

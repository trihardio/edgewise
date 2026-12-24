"""Open to close after a gap, all liquid US companies 2010-2026: which direction, how large against the round trip."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
x = pd.read_parquet(D / "panel.parquet"); x = x[(x.raw >= 5)]
x["xg"] = x.gap - x.sgap; x["oc"] = x.c / x.o - 1 - x.sday; x["on"] = (x.no / x.c - 1); x = x[x.oc.notna()]
bad = (x.oc.abs() > 1) | (x.gap.abs() > 3); print("dropped", bad.sum()); x = x[~bad]
def T(s, d):  # mean in bps, t clustered by day
    m = s.mean(); g = (s - m).groupby(d).sum(); return round(m * 1e4, 1), round(m / (np.sqrt((g ** 2).sum()) / len(s)), 1), len(s), g.size
b = [-9, -.2, -.1, -.07, -.04, -.02, .02, .04, .07, .1, .2, 9]; x["b"] = pd.cut(x.xg, b)
r = []
for nm, q in [("all", x), ("er", x[x.er]), ("8k", x[(x.k8 > 0) & ~x.er]), ("none", x[(x.k8 == 0)]), ("adv100", x[x.adv >= 1e8]), ("adv100er", x[(x.adv >= 1e8) & x.er])]:
    for k, v in q.groupby("b", observed=True):
        if len(v) > 100: r.append((nm, str(k), *T(v.oc, v.d), *[T(v.oc[(v.d.dt.year >= a) & (v.d.dt.year <= e)], v.d)[0] for a, e in ((2010, 2016), (2017, 2021), (2022, 2026))], round(v.on.mean() * 1e4, 1)))
r = pd.DataFrame(r, columns="set gap bps t n days e10_16 e17_21 e22_26 next_on".split()); r.to_csv(D / "daily1.csv", index=False)
print(r[r.set.isin(["all", "er"])].to_string(index=False)); print(r[~r.set.isin(["all", "er"])].drop(columns=["days"]).to_csv(index=False))

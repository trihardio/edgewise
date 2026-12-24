"""What sorts the open-to-close move after a gap: size, liquidity, own volatility, prior run, prior volume. Hedged with SPY, bps, t by day."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
x = pd.read_parquet(D / "panel.parquet"); x["xg"] = x.gap - x.sgap; x["oc"] = x.c / x.o - 1 - x.sday
x = x[(x.raw >= 5) & (x.xg.abs() >= .04) & (x.oc.abs() < 1) & (x.gap.abs() < 3)]; x["ga"] = x.gap / x.atr
def T(v):
    s, d = v.oc, v.d; m = s.mean(); g = (s - m).groupby(d).sum(); return round(m * 1e4), round(m / (np.sqrt((g ** 2).sum()) / len(s)), 1), len(s)
E = {"adv": [1e7, 2e7, 5e7, 1e8, 3e8, 1e13], "atr": [0, .03, .045, .06, .09, 9], "ga": None, "r20": [-9, -.2, -.05, .05, .2, .5, 99], "r5": [-9, -.1, 0, .1, .25, 99], "prv": [0, .7, 1.2, 2, 4, 999], "hh": [0, .3, .5, .75, .95, 9], "pday": [-9, -.05, 0, .05, .1, 9], "sgap": [-9, -.01, -.003, .003, .01, 9], "raw": [5, 10, 20, 50, 150, 1e6]}
out = []
for nm, q in [("up_none", x[(x.xg >= .07) & (x.k8 == 0)]), ("up_er", x[(x.xg >= .07) & x.er]), ("dn_none", x[(x.xg <= -.04) & (x.k8 == 0)]), ("dn_8k", x[(x.xg <= -.04) & (x.k8 > 0) & ~x.er]), ("dn_er", x[(x.xg <= -.07) & x.er])]:
    out.append((nm, "ALL", "", *T(q), T(q[q.d.dt.year < 2018])[0], T(q[q.d.dt.year >= 2018])[0]))
    for k, b in E.items():
        b = b or ([0, 1, 1.5, 2, 3, 99] if nm[:2] == "up" else [-99, -3, -2, -1.5, -1, 0])
        for kk, v in q.groupby(pd.cut(q[k], b), observed=True):
            if len(v) > 60: out.append((nm, k, f"{kk.left:g}..{kk.right:g}", *T(v), T(v[v.d.dt.year < 2018])[0] if (v.d.dt.year < 2018).any() else 0, T(v[v.d.dt.year >= 2018])[0]))
o = pd.DataFrame(out, columns="set by bin bps t n pre18 from18".split()); o.to_csv(D / "daily2.csv", index=False)

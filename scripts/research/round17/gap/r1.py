"""R1 gap convergence, hourly. 20 pairs, long spot + short perp, odd and even quarters side by side."""
import itertools
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily
import engine as E

P = Panel("design", "po pc so sc pr fr pq sq")
g = P.pc / P.sc - 1
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 2e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 5e5)
new = np.isfinite(g).cumsum(0) < 24 * 30                          # listing month: no 30-day median yet, taken apart
a, b = P.idx[0], P.idx[-1]
rows = []
for x, y, T, conf in itertools.product((.005, .0075, .01, .015), (.0, .002), (8, 24, 72), (0, 1)):
    en = (g > x) & (g < .3) & liq
    if conf:
        en &= P.pr > x / 2
    h, tr = E.run(P, en, g < y, g, a, b, maxh=T)
    for o in (True, False):
        s = E.stats(h, tr, odd=o)
        rows.append(dict(x=x * 100, y=y * 100, T=T, prem=conf, q="odd" if o else "even", **s))
t = pd.DataFrame(rows)
t.to_csv(H / "r1.csv", index=False)
z = t[(t.q == "odd") & (t.n >= 40)].sort_values("net", ascending=False).head(8)
print(t.merge(z[["x", "y", "T", "prem"]]).round(2)[["x", "y", "T", "prem", "q", "n", "green", "win", "need", "net", "med", "hold_h", "yr", "dd", "dip"]].to_string(index=False))
print("versions", len(t) // 2, " net>0 in odd:", (t[t.q == "odd"].net > 0).sum())

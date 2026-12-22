"""R1 by year and by source of the gain (gap against funding) for the premium-confirmed cells."""
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily
import engine as E

P = Panel("design", "po pc so sc pr fr pq sq")
g = P.pc / P.sc - 1
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 2e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 5e5)
a, b = P.idx[0], P.idx[-1]
rows = []
for x, y, T in ((.0075, .0, 72), (.0075, -.002, 72), (.0075, -.002, 120), (.01, .0, 72), (.01, -.002, 120), (.005, -.002, 120)):
    en = (g > x) & (g < .3) & liq & (P.pr > x / 2)
    h, tr = E.run(P, en, g < y, g, a, b, maxh=T)
    for yr, z in tr.groupby(tr.t.dt.year):
        s = E.stats(h[h.index.year == yr], z)
        rows.append(dict(x=x * 100, y=y * 100, T=T, year=yr, n=len(z), days=z.t.dt.floor("D").nunique(), g_in=z.g_in.mean() * 100, g_out=z.g_out.mean() * 100, fund=z.fund.mean() * 100, **{k: s.get(k) for k in "net med win need green weeks worst yr dd hold_h dip".split()}))
print(pd.DataFrame(rows).round(2).to_string(index=False))

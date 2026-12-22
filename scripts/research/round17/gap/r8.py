"""R8 inventory: hold the pair, sell the crash gap. Control = the same book without the gap exit. Funding test on closed stamps only."""
import itertools
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily
import engine as E

P = Panel("design", "po pc so sc pr fr pq sq")
g = P.pc / P.sc - 1
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
f = pd.DataFrame(np.nan_to_num(P.fr))
f7, f3 = (f.rolling(24 * d, min_periods=24 * d).sum().to_numpy() / d for d in (7, 3))              # mean funding a day, stamps up to and including hour t
a, b = pd.Timestamp("2020-09-01", tz="UTC"), P.idx[-1]
rows = []
for X, F, slots in itertools.product((None, .01, .02), (-1, .0001, .0003, .0005), (50,)):
    base = liq & (np.abs(g) < .002) & (f7 > F) & (f3 > F)
    lv = (f3 < min(F, 0)) if F > -1 else np.zeros_like(liq)
    if X:
        lv = lv | ((g < -X) & (P.pr < -X / 2))
    h, tr = E.run(P, base, lv, f7, a, b, slots=slots, maxh=24 * 60)
    for q, o in (("odd", True), ("even", False)):
        rows.append(dict(X=X and X * 100, F=F * 100, q=q, **E.stats(h, tr, odd=o)))
    hit = tr[tr.g_out < -(X or .01) / 2]
    rows[-1]["n_gap"] = len(hit)
    rows[-1]["gap_exit"] = hit.g_out.mean() * 100
    rows[-1].update({str(y): z.sum() * 100 for y, z in h.ret.groupby(h.index.year)})
t = pd.DataFrame(rows)
t.to_csv(H / "r8.csv", index=False)
print(t.round(2).drop(columns=["best", "days_on", "med", "n_yr"]).to_string(index=False))

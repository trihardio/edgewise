"""R2b hot-funding pair: hourly decision, next open. est = expected rate a stamp from the premium of the last 8 closed hours."""
import itertools
import numpy as np
import pandas as pd
import engine as E
from common import H, roll_med_daily
from r8m import P, g, mexit

liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
pm = pd.DataFrame(P.pr).rolling(8, min_periods=6).mean().to_numpy()
est = np.nan_to_num(pm + np.clip(1e-4 - pm, -5e-4, 5e-4))
mx = mexit(.015)
a, b = P.idx[24 * 60], P.idx[-1]
rows = []
for hi, lo, T in itertools.product((.0015, .002, .003), (0.0, .0003), (72, 120)):
    h, tr = E.run(P, liq & (est > hi) & (g > 0) & (g < .3), est < lo, est, a, b, slots=20, maxh=T, mx=mx, cap=1.35)
    for q, o in (("odd", True), ("even", False)):
        rows.append(dict(hi=hi * 100, lo=lo * 100, T=T, q=q, **E.stats(h, tr, odd=o)))
    rows[-1]["years"] = " ".join(f"{str(y)[2:]}:{v.mean()*100:+.2f}/{len(v)}/{(v > 0).mean()*100:.0f}%" for y, v in tr.groupby(tr.t.dt.year).net)
t = pd.DataFrame(rows).round(2)
t.to_csv(H / "r2b.csv", index=False)
print(t[["hi", "lo", "T", "q", "n", "green", "weeks", "win", "need", "net", "hold_h", "yr", "dd", "days_on", "years"]].fillna("").to_string(index=False))

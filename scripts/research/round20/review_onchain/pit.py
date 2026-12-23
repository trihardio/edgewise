"""What the vote would have been from the page as it stood at the entry hour. Needs data/farside_copies.csv from timing.py."""
import numpy as np, pandas as pd
from etf import *
c = pd.read_csv(H / "data/farside_copies.csv", parse_dates=["day", "copy_utc"]).dropna(subset=["total_then"]); x = flows(); full = signals(x)
o = Px().O; third = lambda a, b: float((o.loc[b] / o.loc[a] - 1).mean()) if a in o.index and b in o.index else np.nan
for lab, lo, hi, hh in (("page at 02:00-04:00, trade 04:00", 2, 4.01, 4), ("page at 04:00-06:00, trade 08:00", 4, 6, 8), ("page at 06:00-08:00, trade 08:00", 6, 8.01, 8), ("page at 08:00-12:00, trade 12:00", 8, 12.01, 12)):
    r = []
    for d, g in c[(c.hours_after_day_end >= lo) & (c.hours_after_day_end < hi)].groupby("day"):
        g = g.sort_values("copy_utc").iloc[-1]; y = x.loc[:d].copy(); y.iloc[-1] = g.total_then; v = signals(y).iloc[-1]; k = x.index.get_loc(d)
        if k + 1 >= len(x): continue
        a = d + pd.Timedelta(days=1, hours=hh); b = x.index[k + 1] + pd.Timedelta(days=1, hours=hh); m = third(a, min(b, a + pd.Timedelta("72h")))
        r.append((d.year, abs(g.total_then - x[d]) <= 1, v["vote"], full.loc[d, "vote"], v["m5"] != full.loc[d, "m5"], m))
    r = pd.DataFrame(r, columns=["yr", "final", "then", "now", "m5flip", "m"]).dropna()
    if r.empty: continue
    print(f"{lab}: {len(r)} days ({r.yr.value_counts().to_dict()}), figure final {r.final.mean():.0%}, vote differs {(r.then != r.now).mean():.0%}, vote sign differs {(np.sign(r.then) != np.sign(r.now)).mean():.0%}, 5-day rule flips {r.m5flip.mean():.0%} | mean gain per hold: figures of today {100 * (r.now * r.m).mean():+.2f}%, figures then {100 * (r.then * r.m).mean():+.2f}%")

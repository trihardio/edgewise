"""Why +0.94% (drop.py) and +0.08% (crash_candle.py)? Same signals, with and without 'one position a coin'. Design only."""
import re
from pathlib import Path

import pandas as pd

src = (Path(__file__).with_name("crash_candle.py")).read_text(encoding="utf-8")
ns = {"__name__": "x", "__file__": str(Path(__file__).with_name("crash_candle.py"))}
exec(compile(re.sub(r"last = i \+ 1 \+ HOLD", "last = -99", src), "nocool", "exec"), ns)  # noqa: S102
a, _ = ns["events"](*ns["WIN"]["design"])
b = pd.read_csv(Path(__file__).with_name("events_design.csv"), parse_dates=["t"])
key = lambda d: d.sym + d.t.astype(str)  # noqa: E731
rep = a[~key(a).isin(set(key(b)))]
n = lambda d: (d.g - d.c).mean() * 100  # noqa: E731
print(f"all signals {len(a)} net {n(a):+.2f}% | first ones {len(b)} net {n(b):+.2f}% | repeats {len(rep)} net {n(rep):+.2f}% on {rep.t.dt.date.nunique()} days")
s = (rep.g - rep.c).groupby(rep.t.dt.date).agg(["sum", "size"]).sort_values("sum", ascending=False)
print("best repeat days:", ", ".join(f"{d} {v['sum']/(rep.g-rep.c).sum()*100:.0f}% of the gain (n{int(v['size'])})" for d, v in s.head(4).iterrows()))
r2 = rep[~rep.t.dt.date.isin(s.index[:3])]
print(f"repeats without the best 3 days: net {n(r2):+.2f}% (n{len(r2)}); by year", {y: round(n(g), 2) for y, g in rep.groupby(rep.t.dt.year)})

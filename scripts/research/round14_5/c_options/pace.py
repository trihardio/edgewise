"""Round 14.5 C: historical replay of the pace. For each Friday s of the validation sample (S1 engine M trades), the number
of weeks until the 30th trade entered on or after s (needs 30 later trades in the sample). Starts split by whether F2 was
on for both coins, one coin, or none that Friday (the live state on 2026-12-04 and 2026-12-11 is both on). out/pace.csv"""
from pathlib import Path
import numpy as np, pandas as pd
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import forward as F
f = pd.read_csv(F.W3 / "fin_trades_V36.csv", parse_dates=["entry", "exit"])
s1 = f[f.entry >= F.SPLIT].reset_index(drop=True)
wk = F.weekly(s1, "2023-01-06", "2026-12-04")
n = (~np.isnan(wk)).sum(1); cum = np.cumsum(n)
rows = []
for s in range(len(wk)):
    base = cum[s - 1] if s else 0
    j = np.searchsorted(cum, base + 30)  # first week index where cumulative >= base+30
    if j < len(wk):
        rows.append({"start_week": s, "state": int(n[s]), "weeks_to_30": j - s + 1})
r = pd.DataFrame(rows); r.to_csv(F.OUT / "pace.csv", index=False)
print("starts with 30 later trades:", len(r), "of", len(wk))
for k, g in r.groupby("state"):
    print("trades in start week", k, "starts", len(g), "median weeks", g.weeks_to_30.median(), "range", g.weeks_to_30.min(), g.weeks_to_30.max())
print("all: median", r.weeks_to_30.median(), "p5/p95", r.weeks_to_30.quantile(.05), r.weeks_to_30.quantile(.95))

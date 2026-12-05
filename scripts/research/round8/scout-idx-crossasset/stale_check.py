"""Stale-close check: share of sessions whose Close equals the previous Close, by year, and longest unchanged run.
Counts only (no returns, no relationships)."""
import sys, pandas as pd
from pathlib import Path
CACHE = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-crossasset/cache"
def load(t):
    return pd.read_csv(CACHE/(t.replace("^","_").replace("=","_")+".csv"), index_col=0, parse_dates=True)["Close"].dropna()
for t in sys.argv[1:]:
    c = load(t); same = (c.diff()==0)
    run = (same != same.shift()).cumsum(); mx = same.groupby(run).sum().max()
    by = same.groupby(c.index.year).mean().round(2)
    yrs = {int(k): v for k, v in by.items() if k >= 2009}
    big = c.index.to_series().diff().dt.days; g = big[big>10]
    print(t, "unchanged-close share:", round(float(same.mean()),3), "longest run", int(mx), "gaps>10d:", [(str(i.date()),int(v)) for i,v in g.items()][:6])
    print("   by year:", yrs)

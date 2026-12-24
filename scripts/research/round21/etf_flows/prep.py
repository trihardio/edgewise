"""ProShares' own daily file (NAV and shares outstanding of every fund) -> data/nav.parquet, with a check by year."""
import pandas as pd, numpy as np
from pathlib import Path
D = Path(__file__).parent / "data"
d = pd.read_csv(D / "historical_nav.csv", dtype=str, usecols=[0, 2, 3, 4, 7, 8]); d.columns = ["d", "s", "nav", "prior", "sh", "aum"]
d["d"] = pd.to_datetime(d.d, format="%m/%d/%Y").astype("datetime64[ns]")
for c in ("nav", "prior", "sh", "aum"): d[c] = pd.to_numeric(d[c].str.replace(",", ""), errors="coerce")
d = d.sort_values(["s", "d"]).drop_duplicates(["s", "d"]).reset_index(drop=True)
d.to_parquet(D / "nav.parquet")
if __name__ == "__main__":
    print(len(d), d.s.nunique(), "missing", d.isna().sum().to_dict())
    last = d.groupby("s").d.agg(["min", "max", "count"]); print("funds ended before Dec 2026:", (last["max"] < "2026-12-01").sum())
    y = d.d.dt.year; print(pd.DataFrame(dict(funds=d.groupby(y).s.nunique(), rows=d.groupby(y).size(), days=d.groupby(y).d.nunique(), weekend=(d.d.dt.dayofweek > 4).groupby(y).sum(), flat_share=(d.groupby("s").sh.diff() == 0).groupby(y).mean().round(2), jump30=(d.groupby("s").sh.pct_change().abs() > .3).groupby(y).sum(), aumerr=((d.sh * 1000 * d.nav / d.aum - 1).abs() > .01).groupby(y).sum())).to_string())

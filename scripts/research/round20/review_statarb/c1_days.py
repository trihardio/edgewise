"""Crash Net rebuild, step 1: per coin and day (00:00 UTC) the volatility, the 14-day median volume and the age, from raw 1h bars."""
import sys, numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[1]; P2 = R.parent / "round16/p2_data"; OUT = Path(__file__).parent / "data"
u = pd.read_csv(P2 / "universe.csv", parse_dates=["first_traded_bar", "last_traded_bar"])
u = u[u.use_series & ~u.not_a_coin & u.first_traded_bar.notna()]
rows = []
for r in u.itertuples():
    f = P2 / r.exchange / "1h" / f"{r.symbol}.parquet"
    if not f.exists():
        continue
    d = pd.read_parquet(f, columns=["close", "quote_volume"])
    d = d[(d.index >= r.first_traded_bar) & (d.index <= r.last_traded_bar)]
    if len(d) < 721:
        continue
    ret = np.log(d.close).diff()
    v = ret.rolling(720, min_periods=700).std()
    day = d.index.floor("D")
    qv = d.quote_volume.groupby(day).sum()
    # value known at 00:00 of day D = last hourly bar of day D-1
    vd = v.groupby(day).last()
    x = pd.DataFrame({"v": vd, "med": qv.rolling(14, min_periods=14).median()})
    x.index = x.index + pd.Timedelta(days=1)
    x["age"] = (x.index - r.first_traded_bar).total_seconds() / 86400
    x = x[(x.age >= 30) & x.v.notna() & (x.med >= 5e5) & (x.index <= r.last_traded_bar)]
    if len(x):
        x["ex"] = r.exchange; x["sym"] = r.symbol
        rows.append(x.reset_index(names="day"))
a = pd.concat(rows); a.to_parquet(OUT / "days.parquet")
print(len(a), a.sym.nunique()); print(a.groupby(a.day.dt.year).sym.nunique())

"""Sanity of the store: who is flat, who jumps, does the store agree with the reviewers' daily panel."""
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
rd = lambda k: pd.read_parquet(H / f"data/daily_{k}.parquet")
o, h, l, c, q = (rd(k) for k in ("open", "high", "low", "close", "qv"))
coins = pd.read_parquet(H / "data/coins.parquet").set_index("key")
flat = (h == l) & c.notna()
print("flat days with volume", int((flat & (q > 0)).sum().sum()), "without", int((flat & (q <= 0)).sum().sum()))
t = flat.sum().sort_values(ascending=False)
print("coins holding most flat days", t.head(8).to_dict())
last = pd.DataFrame({"last_day": c.apply(lambda s: s.last_valid_index()), "last_trade": q.where(q > 0).apply(lambda s: s.last_valid_index())})
gap = (last.last_day - last.last_trade).dt.days
print("coins whose bars run on after the last trade:", int((gap > 1).sum()), "of", len(gap), "| by venue", (gap > 1).groupby(coins.exchange).sum().to_dict())
r = c.pct_change(fill_method=None)
j = r.stack(); j = j[j.abs() > 1.5]
print("days over +150%:", len(j)); print(j.sort_values(ascending=False).head(14).round(2).to_string())
P = pd.read_parquet(H.parents[1] / "round19/review_flowbook/data/close.parquet").astype(float)
P = P.loc[:"2026-11-30"]
mine = c.loc[:"2026-11-30", [k for k in c if k.startswith("binance:")]].rename(columns=lambda k: k.split(":")[1])
both = [k for k in P if k in mine]
d = (mine[both] / P[both].reindex(mine.index) - 1).abs()
print("against the reviewer's panel:", len(both), "coins, largest median gap", float(d.median().max()), "share over 1%", float((d > .01).sum().sum() / d.notna().sum().sum()))
f = np.load(H / "data/hourly.npy", mmap_mode="r"); r = coins.loc["binance:BTCUSDT"]
x = pd.Series(np.asarray(f[r.a:r.b, 5]), pd.date_range(pd.Timestamp(r.t0, unit="s"), periods=r.b - r.a, freq="h"))
print("BTC funding events a month", x[x != 0].resample("MS").size().iloc[[0, 12, 40, -3, -2, -1]].tolist(), "ends", x.index[-1])
print("coins with December bars", int(c.loc["2026-12-10"].notna().sum().sum()))
print("rows mine only", int((mine[both].notna() & P[both].reindex(mine.index).isna()).sum().sum()), "theirs only", int((mine[both].isna() & P[both].reindex(mine.index).notna()).sum().sum()))

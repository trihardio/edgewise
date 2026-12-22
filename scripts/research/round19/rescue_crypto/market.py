"""Hourly equal-weight market index (yesterday's top 100, at least $2M a day) and BTC, open to open."""
from common import *
R = rank_daily().shift(1)
keys = [k for k in R.columns if (R[k] <= 100).any()]
idx = pd.date_range("2020-01-01", "2026-12-01", freq="h", tz="UTC", inclusive="left")
num, den = np.zeros(len(idx)), np.zeros(len(idx))
for k in keys:
    o = hourly(k)["open"].reindex(idx)
    r = (o.shift(-1) / o - 1).clip(-.9, 2).to_numpy()
    m = (R[k] <= 100).reindex(idx.floor("D")).to_numpy() & np.isfinite(r)
    num[m] += r[m]; den[m] += 1
mk = np.where(den > 0, num / np.maximum(den, 1), 0)
b = hourly("binance:BTCUSDT")["open"].reindex(idx).ffill()
pd.DataFrame({"mkt": mk, "n": den, "btc": (b.shift(-1) / b - 1).fillna(0).to_numpy()}, idx).to_parquet(DATA / "market.parquet")
print(len(keys), pd.Series(mk, idx).groupby(idx.year).sum().round(2).to_dict())

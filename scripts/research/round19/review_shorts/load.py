"""Hourly bars and funding of the first 130 days of every coin perp, from round 16's raw files (not the lab's arrays).
Output data/bars.npz: X rows = hour, open, high, low, close, quote volume, funding paid at the start of that hour."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
R = H.parent.parent
sys.path[:0] = [str(R / "round16/p2_crypto"), str(R / "round16/p2_data")]
import lib, panel

DAYS = 130
u = lib.universe()
use = u[u.tests_use.isin(["binance", "bybit"]) & u.use_series]
X, meta, n = [], [], 0


def add(key, coin, df, fund):
    global n
    X.append(np.column_stack([df[c].to_numpy(float) for c in ("hr", "open", "high", "low", "close", "qv")] + [fund]))
    meta.append((key, coin, n, n + len(df), int(df.hr.iloc[0])))
    n += len(df)


for r in use.itertuples():
    try:
        d = panel.load(r.symbol, "1h", r.exchange)
    except FileNotFoundError:
        print("no bars", r.exchange, r.symbol); continue
    if d.empty:
        continue
    d = d[d.index < d.index[0].floor("D") + pd.Timedelta(days=DAYS)]
    d = d.assign(hr=(d.index.view("int64") if d.index.unit == "ns" else d.index.as_unit("ns").view("int64")) // 3_600_000_000_000, qv=d.quote_volume)
    f = lib.funding(r.exchange, r.symbol)
    fu = np.zeros(len(d))
    if f is None or not len(f):
        print("no funding", r.exchange, r.symbol)
    else:
        fh = pd.Series(f.to_numpy(float), pd.DatetimeIndex(f.index).as_unit("ns").round("h").view("int64") // 3_600_000_000_000).groupby(level=0).sum()
        fu = fh.reindex(d.hr).fillna(0).to_numpy()
    add(f"{r.exchange}:{r.symbol}", r.coin, d, fu)
coin = {r.symbol: r.coin for r in u.itertuples()}
for p in sorted((H.parent / "shorts/data/byb").glob("*.parquet")):   # raw Bybit API bars, downloaded by the lab
    d = pd.read_parquet(p).sort_values("hr").dropna(subset=["open"])
    d = d[d.qv.cumsum() > 0]
    if d.empty:
        print("empty", p.stem); continue
    d = d[d.hr < d.hr.iloc[0] // 24 * 24 + DAYS * 24]
    add(f"bybitE:{p.stem}", coin.get(p.stem, p.stem[:-4]), d, d.fund.fillna(0).to_numpy(float))
m = pd.DataFrame(meta, columns=["key", "coin", "i0", "i1", "h0"])
np.savez(H / "data/bars.npz", X=np.vstack(X).astype(np.float64))
m.to_csv(H / "data/meta.csv", index=False)
print(m.key.str.split(":").str[0].value_counts().to_dict(), n)

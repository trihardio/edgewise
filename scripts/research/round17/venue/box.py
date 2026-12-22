"""Route 2d map: the same quarterly on Binance and Bybit (coin-margined, both deliver at 08:00 UTC on the same Friday). Gap in bps at 00:00."""
import re

import pandas as pd

from dated import HERE, U

end = U("2024-01-01")
Q = {3: "H", 6: "M", 9: "U", 12: "Z"}
rows = []
for f in sorted((HERE / "data/dated_cm").glob("*USD_*.parquet")):
    c, e = f.stem.split("USD_")
    exp = pd.to_datetime(e, format="%y%m%d").tz_localize("UTC") + pd.Timedelta(hours=8)
    b = HERE / f"data/bybit_dated/{c}USD{Q[exp.month]}{e[:2]}.parquet"
    if exp >= end or not b.exists():
        continue
    x = pd.read_parquet(f, columns=["open", "volume"]).join(pd.read_parquet(b, columns=["open", "volume"]), lsuffix="_a", rsuffix="_b", how="inner")
    x = x[(x.index < exp - pd.Timedelta(days=3)) & (x.volume_a > 0) & (x.volume_b > 0)]
    g = (x.open_a / x.open_b - 1) * 1e4
    rows.append(dict(coin=c, exp=e, hours=len(g), med=g.median(), p5=g.quantile(.05), p95=g.quantile(.95), over28=(g.abs() > 28).mean() * 100, over56=(g.abs() > 56).mean() * 100, days56=g[g.abs() > 56].index.floor("D").nunique()))
t = pd.DataFrame(rows)
t.to_csv(HERE / "box_design.csv", index=False)
print(t.round(1).to_string(index=False))

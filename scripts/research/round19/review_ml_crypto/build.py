"""Extra daily panels the review needs, from raw caches: premium mean and spot volume. Price/flow/funding panel is
review_flowbook/build.py, which another reviewer rebuilt from the raw hourly archive (not lab code)."""
import glob, os
import numpy as np, pandas as pd
R = "./"
days = pd.date_range("2020-01-01", "2026-11-30", tz="UTC")
cols = pd.read_parquet(R + "scripts/research/round19/review_flowbook/data/close.parquet").columns
for name, sub, col, how in (("prem", "premium_1h", "p_close", "mean"), ("spot", "spot_1h", "quote_volume", "sum")):
    d = {}
    for p in glob.glob(R + f"data/cache/binance_vision/{sub}/*.parquet"):
        s = os.path.basename(p)[:-8]
        x = pd.read_parquet(p, columns=[col])[col]
        x.index = pd.to_datetime(x.index, utc=True)
        g = x.groupby(x.index.floor("D")); v = getattr(g, how)()
        d[s] = v.where(g.size() >= 20)
    m = pd.DataFrame(d).reindex(days).astype("float32"); print(name, m.shape, "coins not in perp panel:", len(set(m) - set(cols)))
    m.to_parquet(f"data/{name}.parquet")

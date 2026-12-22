"""Does the stock-perp reversal show in the shares themselves, 2013-2026? Same names (today's hot list, so a flattering set), signal at the close, trade at that close or next open."""
from tf import legs, stat
import pandas as pd, numpy as np
C, O, V = (pd.read_parquet(f"data/us_{k}.parquet").astype(float) for k in ("Close", "Open", "Volume")); C.index = pd.to_datetime(C.index); O.index = V.index = C.index
u = ((C * V).rolling(20).median() > 3e7) & (C.notna().cumsum() > 60) & (C > 3)
for px, nm in ((C, "at close"), (O.shift(-1), "next open")):
    ret = px.shift(-1) / px - 1; vol = (C / C.shift(1) - 1).rolling(20).std()
    for n in (1, 2, 5, 7):
        for H in (1, 5):
            T = legs((-np.log(C).diff(n)).where(u), vol).rolling(H, min_periods=1).mean(); D = (T - (T.shift(1) * (1 + ret.shift(1).fillna(0))).fillna(0)).abs().sum(axis=1)
            g = (T * ret.fillna(0)).sum(axis=1); r = (g - D * 8e-4)["2013":]
            print(f"{nm:9s} look{n} H{H} {stat(r, 252)} gross {g['2013':].mean() * 252:6.1%} |", " ".join(f"{x.mean() * 25200:4.0f}" for _, x in r.groupby(r.index.year)))

"""Spot daily panel 2017-08..2026-11: every Binance USDT pair ever listed, dead ones included. A pair with a trading gap over
3 days is split (relists, redenominations and reused tickers become a new coin). Writes data/spot_<field>.parquet."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
HERE = Path(__file__).resolve().parent
R = HERE.parents[3]
sys.path.insert(0, str(R / "scripts/research"))
import crypto_pit_data as P  # noqa: E402

out = {k: {} for k in ("open", "high", "low", "close", "qv")}
for f in sorted((R / "data/cache/binance_vision/spot_1d").glob("*.parquet")):
    s = f.stem
    if not P.is_coin(s):
        continue
    d = pd.read_parquet(f)
    d = d[(d["volume"] > 0) & (d["close"] > 0) & (d["low"] > 0)]
    if len(d) < 5:
        continue
    seg = (d.index.to_series().diff() > pd.Timedelta(days=3)).cumsum()
    for g, x in d.groupby(seg.to_numpy()):
        for k, c in zip(out, ("open", "high", "low", "close", "quote_volume")):
            out[k][s if g == 0 else f"{s}#{g}"] = x[c]
for k, v in out.items():
    m = pd.DataFrame(v).sort_index().astype(np.float32)
    m.to_parquet(HERE / f"data/spot_{k}.parquet")
print(m.shape, m.index[0], m.index[-1])

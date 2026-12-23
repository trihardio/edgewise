"""Binance dated futures, daily bars, current and next quarter, coin-margined (dapi) and USDT-margined (fapi). Small pages, one at a time.
Bars open at 00:00 UTC. Written to data/fut_<cm|um>_<coin>_<cq|nq>.parquet: open, close, volume."""
import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dl

D = Path(__file__).resolve().parent / "data"
JOBS = [("cm", "ETH"), ("um", "BTC"), ("um", "ETH")] + [("cm", c) for c in "SOL XRP LINK BNB".split()]
END = pd.Timestamp("2026-12-22", tz="UTC")
for k, c in JOBS:
    for tag, ct in (("cq", "CURRENT_QUARTER"), ("nq", "NEXT_QUARTER")):
        f = D / f"fut_{k}_{c}_{tag}.parquet"
        if f.exists():
            continue
        base = "https://dapi.binance.com/dapi/v1" if k == "cm" else "https://fapi.binance.com/fapi/v1"
        t, rows = pd.Timestamp("2020-08-01", tz="UTC"), []
        while t < END:
            e = min(t + pd.Timedelta(days=199), END)
            u = (f"{base}/continuousKlines?pair={c}{'USD' if k == 'cm' else 'USDT'}&contractType={ct}&interval=1d&limit=500"
                 f"&startTime={int(t.timestamp() * 1000)}&endTime={int(e.timestamp() * 1000)}")
            try:
                rows += dl.js(u) or []
            except Exception as x:
                print(k, c, tag, t.date(), str(x)[:80], flush=True)
            t = e + pd.Timedelta(days=1)
            time.sleep(.3)
        if rows:
            d = pd.DataFrame(rows).iloc[:, [0, 1, 4, 5]].astype(float)
            d.columns = ["t", "o", "c", "v"]
            d.index = pd.to_datetime(d.pop("t").astype("int64"), unit="ms", utc=True)
            d = d[~d.index.duplicated()].sort_index()
            tmp = f.with_suffix(".tmp")
            d.to_parquet(tmp)
            tmp.rename(f)
            print(k, c, tag, len(d), d.index[0].date(), d.index[-1].date(), "flat", int((d.o == d.c).sum()), "no volume", int((d.v == 0).sum()), flush=True)

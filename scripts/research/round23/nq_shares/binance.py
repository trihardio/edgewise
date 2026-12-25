"""Binance's QQQ and SPY perpetuals (listed 6 April 2026), one-minute bars: a free price without a key and without a delay. Small requests, one at a time."""
import json, time, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).resolve().parent / "data"
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=30))
for s in ("QQQUSDT", "SPYUSDT"):
    f = D / f"bn_{s}_1m.parquet"
    if f.exists(): continue
    t, rows = int(pd.Timestamp("2026-04-06", tz="UTC").timestamp() * 1000), []
    while t < time.time() * 1000 - 120000:
        k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1m&startTime={t}&limit=1500")
        if not k: break
        rows += k; t = k[-1][0] + 60000; time.sleep(.6)
    d = pd.DataFrame(rows).iloc[:, :8]; d.columns = ["t", "open", "high", "low", "close", "volume", "x", "quote"]
    d = d.drop(columns="x").astype(float); d["time"] = pd.to_datetime(d.t, unit="ms", utc=True); d.to_parquet(f)
    print(s, len(d), d.time.min(), d.time.max(), "flat", round((d.high == d.low).mean(), 3), flush=True)

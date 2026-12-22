"""Bybit hourly perp bars and funding for coins that also trade on Binance (public v5 API, one connection, no key).
Usage: fetch_bybit.py design | sealed. Files: cache/bybit_<mode>/<sym>.parquet (open, close, turnover), _f.parquet (rate)."""
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
MODE = sys.argv[1]
if MODE == "sealed":
    assert (H / "FREEZE.md").exists()
A, B = {"design": ("2021-01-01", "2024-01-01"), "sealed": ("2023-12-01", "2026-11-28")}[MODE]
A, B = (int(pd.Timestamp(x, tz="UTC").timestamp() * 1000) for x in (A, B))
D = H / f"cache/bybit_{MODE}"
D.mkdir(exist_ok=True)
syms = np.load(H / f"cache/{MODE}.npz")["syms"].astype(str)
u = pd.read_csv(H.parents[1] / "round16/p2_data/universe.csv")
by = set(u[u.exchange == "bybit"].symbol)


def get(path, **q):
    url = "https://api.bybit.com/v5/market/" + path + "?" + "&".join(f"{k}={v}" for k, v in q.items())
    for i in range(6):
        try:
            r = json.load(urllib.request.urlopen(url, timeout=20))
            if r["retCode"] == 0:
                return r["result"]["list"]
            print("  code", r["retCode"], r["retMsg"][:60], q["symbol"], flush=True)
        except Exception as e:  # noqa: BLE001
            print("  retry", type(e).__name__, q["symbol"], flush=True)
        time.sleep(2 ** i * .5)
    raise SystemExit("Bybit does not answer")


for c in syms:
    if c not in by or (D / f"{c}_f.parquet").exists():
        continue
    out, end = [], B - 1
    while end > A:
        x = get("kline", category="linear", symbol=c, interval=60, start=A, end=end, limit=1000)
        if not x:
            break
        out += x
        end = int(x[-1][0]) - 1
        time.sleep(.06)
        if len(x) < 1000:
            break
    if not out:
        pd.DataFrame({"rate": []}).to_parquet(D / f"{c}_f.parquet")
        continue
    k = pd.DataFrame(out, columns="t open high low close vol turnover".split()).astype(float)
    k.index = pd.to_datetime(k.pop("t").astype("int64"), unit="ms", utc=True)
    k.sort_index()[["open", "high", "low", "close", "turnover"]].astype("float32").to_parquet(D / f"{c}.parquet")
    out, end, lo = [], B - 1, int(k.index.min().timestamp() * 1000)
    while end > lo:
        x = get("funding/history", category="linear", symbol=c, startTime=lo, endTime=end, limit=200)
        if not x:
            break
        out += x
        end = int(x[-1]["fundingRateTimestamp"]) - 1
        time.sleep(.06)
        if len(x) < 200:
            break
    f = pd.DataFrame({"rate": [float(z["fundingRate"]) for z in out]}, pd.to_datetime([int(z["fundingRateTimestamp"]) for z in out], unit="ms", utc=True)).sort_index()
    f.to_parquet(D / f"{c}_f.parquet")
    print(c, len(k), len(f), flush=True)
print("done", flush=True)

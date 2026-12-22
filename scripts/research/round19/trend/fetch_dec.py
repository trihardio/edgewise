"""Extends the spot panel from 2026-11-28 to yesterday with Binance's public klines (no backtest has read these days)."""
import json, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent / "data"
F = {k: pd.read_parquet(H / f"spot_{k}.parquet") for k in ("open", "high", "low", "close", "qv")}
c = F["close"]; live = [s for s in c.columns if c[s].iloc[-3:].notna().any()]
info = json.loads(urllib.request.urlopen("https://data-api.binance.vision/api/v3/exchangeInfo?permissions=SPOT", timeout=30).read())
trading = {s["symbol"] for s in info["symbols"] if s["status"] == "TRADING" and s["quoteAsset"] == "USDT"}
def one(s):
    b = s.split("#")[0]
    for k in range(5):
        try:
            return s, json.loads(urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?symbol={b}&interval=1d&startTime=1795651200000&limit=60", timeout=20).read())
        except Exception as e: time.sleep(1 + k)
    return s, None
with ThreadPoolExecutor(6) as ex: R = dict(ex.map(one, live))
today = pd.Timestamp("2026-12-22", tz="UTC"); new = {k: {} for k in F}
for s, r in R.items():
    if not r: continue
    t = pd.to_datetime([x[0] for x in r], unit="ms", utc=True); ok = t < today
    for k, j in zip(F, (1, 2, 3, 4, 7)): new[k][s] = pd.Series([float(x[j]) for x in r], t)[ok]
q = pd.DataFrame(new["qv"])
import sys; sys.path.insert(0, str(H.parents[2])); import crypto_pit_data as P
fresh = sorted(x for x in trading if P.is_coin(x) and x not in {s.split("#")[0] for s in c.columns}); print("listed since:", fresh)
for k in F:
    n = pd.DataFrame(new[k]); n = n.where(q > 0); m = pd.concat([F[k], n[n.index > F[k].index[-1]]]).astype(np.float32)
    a = n[n.index <= F[k].index[-1]]; d = (a / F[k].reindex(index=a.index, columns=a.columns) - 1).abs().max().max(); print(k, m.shape, m.index[-1].date(), "overlap error", round(float(d), 6))
    m.to_parquet(H / f"spotx_{k}.parquet")
print("no data", [s for s, r in R.items() if not r], "alive", int(m.iloc[-1].notna().sum()))

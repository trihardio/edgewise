"""December 2026 for the perp panel: 4-hour bars and funding from Binance's public futures API, all coins on the panel that still trade."""
import json, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

H = Path(__file__).resolve().parent
T = H.parents[1] / "round19/trend/data/p4_open.parquet"
names = [c.split(":")[1] for c in pq.ParquetFile(T).schema_arrow.names if c.startswith("binance:") and c.endswith("USDT")]
last = pd.read_parquet(T, columns=[f"binance:{c}" for c in names]).iloc[-6:].notna().any()
live = [c.split(":")[1] for c in last.index[last]]


def get(u):
    for n in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request("https://fapi.binance.com" + u, headers={"User-Agent": "paper-research-reader"}), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 400:
                return []
            print(u, e, flush=True)
            time.sleep(20 * (n + 1))
        except OSError as e:
            time.sleep(5 * (n + 1))
    return []


a = int(pd.Timestamp("2026-11-29", tz="UTC").timestamp() * 1000)
O, Q, F = {}, {}, {}
for k, c in enumerate(live):
    r = get(f"/fapi/v1/klines?symbol={urllib.parse.quote(c)}&interval=4h&startTime={a}&limit=400")
    ix = pd.to_datetime([x[0] for x in r], unit="ms")
    O[c], Q[c] = pd.Series([float(x[1]) for x in r], ix), pd.Series([float(x[7]) for x in r], ix)
    g = get(f"/fapi/v1/fundingRate?symbol={urllib.parse.quote(c)}&startTime={a}&limit=1000")
    s = pd.Series([float(x["fundingRate"]) for x in g], pd.to_datetime([x["fundingTime"] for x in g], unit="ms").floor("h"))
    F[c] = s.groupby(level=0).sum()
    time.sleep(.3)
    if k % 100 == 0:
        print(k, c, len(r), len(g), flush=True)
for n, x in (("open", O), ("qv", Q), ("fund", F)):
    pd.DataFrame(x).astype("float32").to_parquet(H / f"data/dec_{n}.parquet")
print("done", len(live), "coins", O["BTCUSDT"].index[-1])

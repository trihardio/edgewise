"""Coinbase daily bars (USD pairs, delisted included) of every coin with a Binance perp, 2020 on. Coins already fetched by round 19 are read from there."""
import json, sys, time, urllib.error, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
from base import D, RS, Pan
O = D / "cb"; O.mkdir(exist_ok=True); old = {p.stem for p in (RS / "round19/trend/data/cb").glob("*.parquet")}
def g(u):
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 404: return []
            time.sleep(3 * (k + 1))
        except OSError: time.sleep(5 * (k + 1))
    raise SystemExit("gave up " + u)
have = {p["base_currency"] for p in g("https://api.exchange.coinbase.com/products") if p["quote_currency"] == "USD"}; todo = [c for c in sorted(set(Pan("2020-01-01").coin)) if c in have and c not in old]; print(len(todo), "coins,", len(set(Pan("2020-01-01").coin) & old), "on disk", flush=True)
for i, c in enumerate(todo):
    f = O / f"{c}.parquet"
    if f.exists(): continue
    rows, end, miss = [], pd.Timestamp("2026-12-24"), 0
    while end > pd.Timestamp("2020-01-01") and miss < 2:
        a = end - pd.Timedelta(days=299); r = g(f"https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=86400&start={a:%Y-%m-%dT00:00:00Z}&end={end:%Y-%m-%dT00:00:00Z}"); rows += r; miss = 0 if r else miss + 1; end = a - pd.Timedelta(days=1); time.sleep(.2)
    pd.DataFrame(rows, columns=["ts", "low", "high", "open", "close", "vol"]).drop_duplicates("ts").to_parquet(f)
    if i % 25 == 0: print(i, c, len(rows), flush=True)
print("done", flush=True)

"""Step 2: objective check of the hand map. For each mapped coin, DefiLlama's free coins API price of the CoinGecko id
(https://coins.llama.fi/prices/historical/<ts>/coingecko:<id>) against the Binance perp's open on one day before the
cut (2024-06-01, or 30 days before the perp's last pre-cut day when it stopped earlier). Ratio outside 0.8-1.25 = flag.

  .venv/bin/python -I scripts/research/round8/unlock-cliffs/price_check.py
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

UA = {"User-Agent": "research-client/0.1"}
rows = []
for slug, (gecko, perp) in lib.mapping().items():
    d = lib.perp_daily(perp)
    if d is None:
        rows.append((slug, gecko, perp, None, None, None, "no perp bars before cut"))
        continue
    day = pd.Timestamp("2024-06-01", tz="UTC")
    if d.index[-1] < day or d.index[0] > day:
        day = d.index[-1] - pd.Timedelta("30D") if d.index[-1] < day else d.index[-1]
        day = max(day, d.index[0])
    day = d.index[d.index.searchsorted(day)]
    mult = 1000 if perp.startswith("1000") else 1
    url = f"https://coins.llama.fi/prices/historical/{int(day.timestamp())}/coingecko:{gecko}"
    try:
        j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read())
        px = j["coins"].get(f"coingecko:{gecko}", {}).get("price")
    except Exception as e:  # noqa: BLE001
        px = None
        print("ERR", slug, str(e)[:60])
    o = float(d.loc[day, "open"]) / mult
    ratio = (o / px) if px else None
    flag = "" if ratio and 0.8 <= ratio <= 1.25 else "FLAG"
    rows.append((slug, gecko, perp, f"{day:%Y-%m-%d}", px, o, flag if px else "no price"))
    time.sleep(0.4)
df = pd.DataFrame(rows, columns=["slug", "gecko", "perp", "day", "llama_px", "perp_open", "flag"])
df["ratio"] = df["perp_open"] / df["llama_px"]
df.to_csv(lib.OUT / "price_check.csv", index=False)
print(len(df), "mapped;", int((df["flag"] == "").sum()), "within 0.8-1.25;", "others:")
print(df[df["flag"] != ""][["slug", "gecko", "perp", "day", "llama_px", "perp_open", "flag"]].to_string(index=False))

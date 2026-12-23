"""The last 30 days of the three Binance ratios, daily at 00:00 UTC, for the 100 most traded perps of November 2026 (= the members of December)."""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path

import pandas as pd

from ev import D, H, panel

o, f, q = panel()
n = q[(q.index >= "2026-11-01") & (q.index < "2026-12-01")].sum().nlargest(130)
names = pd.read_parquet(D / "dec_open.parquet").columns
full = {re.sub(r"^1(?:000)+", "", c[:-4]): c for c in names}
rows = []
for k, c in enumerate(n.index):
    s = full.get(c)
    if not s:
        continue
    for ep, col, key in (("topLongShortPositionRatio", "ttp", "longShortRatio"), ("topLongShortAccountRatio", "tta", "longShortRatio"), ("globalLongShortAccountRatio", "ls", "longShortRatio")):
        for t in range(4):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://fapi.binance.com/futures/data/{ep}?symbol={urllib.parse.quote(s)}&period=1d&limit=30", headers={"User-Agent": "paper-research-reader"}), timeout=30))
                rows += [(s, col, x["timestamp"], float(x[key])) for x in r]
                break
            except OSError as e:
                print(s, ep, e, flush=True)
                time.sleep(10)
        time.sleep(.3)
x = pd.DataFrame(rows, columns=["sym", "col", "t", "v"])
x["t"] = pd.to_datetime(x.t, unit="ms")
x.to_parquet(D / "dec_ratio.parquet")
print(len(x), x.sym.nunique(), x.t.min(), x.t.max())

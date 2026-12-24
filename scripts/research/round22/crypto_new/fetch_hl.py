"""First trading day of every Hyperliquid perp (delisted ones stay in the list), from its daily candles."""
import json, sys, time, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
D = Path(__file__).resolve().parent / "data"
def g(b): return json.load(urllib.request.urlopen(urllib.request.Request("https://api.hyperliquid.xyz/info", json.dumps(b).encode(), {"Content-Type": "application/json", "User-Agent": "paper-research-reader"}), timeout=40))
u = g({"type": "meta"})["universe"]; print(len(u), "perps", sum(bool(q.get("isDelisted")) for q in u), "delisted"); r = []
for q in u:
    for k in range(5):
        try: c = g({"type": "candleSnapshot", "req": {"coin": q["name"], "interval": "1d", "startTime": 1640995200000, "endTime": 1798000000000}}); break
        except OSError: time.sleep(10 * (k + 1))
    c = [a for a in c if float(a["v"]) > 0]
    if c: r.append((q["name"], pd.Timestamp(c[0]["t"], unit="ms"), pd.Timestamp(c[-1]["t"], unit="ms"), len(c), sum(float(a["v"]) * float(a["c"]) for a in c[:7])))
    time.sleep(.6)
x = pd.DataFrame(r, columns="coin first last days usd7".split()); x.to_parquet(D / "hl_first.parquet"); print(x["first"].dt.to_period("Q").value_counts().sort_index().to_dict())

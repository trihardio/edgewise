"""Gate.io daily contract statistics from 2023-10-11 (top traders' positions and accounts, all accounts), one request a coin. Delisted coins still answer."""
import json, time, urllib.error, urllib.parse, urllib.request

import pandas as pd

from ev import D, panel

OUT = D / "gate"
OUT.mkdir(exist_ok=True)
o, f, q = panel()
m = q[q.index >= "2023-09-01"].resample("MS").sum()
L = sorted({c for _, r in m.iterrows() for c in r.nlargest(100).index})
print(len(L), "coins", flush=True)
for k, c in enumerate(L):
    if (OUT / f"{c}.parquet").exists() or (OUT / f"{c}.none").exists():
        continue
    r = None
    for t in range(6):
        try:
            u = f"https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract={urllib.parse.quote(c)}_USDT&interval=1d&limit=2000"
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60))
            break
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                break
            time.sleep(5 * (t + 1))
        except OSError as e:
            time.sleep(5 * (t + 1))
    if isinstance(r, list) and r:
        x = pd.DataFrame(r)
        x = x.reindex(columns=["time", "top_lsr_size", "top_lsr_account", "lsr_account", "long_users", "short_users", "top_long_account", "top_short_account", "open_interest_usd", "long_liq_usd", "short_liq_usd"])
        x["t"] = pd.to_datetime(x.time, unit="s")
        x.drop(columns="time").to_parquet(OUT / f"{c}.parquet")
    else:
        (OUT / f"{c}.none").touch()
    time.sleep(.3)
    if k % 50 == 0:
        print(k, c, len(r or []), flush=True)
print("done", len(list(OUT.glob("*.parquet"))), "with data,", len(list(OUT.glob("*.none"))), "without", flush=True)

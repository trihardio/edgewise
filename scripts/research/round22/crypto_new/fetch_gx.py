"""Gate perps that are NOT on Binance, dead ones in: daily candles, daily statistics and funding from Gate's public API (the coins the Gate Crowd Book never saw). `fetch_gx.py crypto|stocks`"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
D = Path(__file__).resolve().parent / "data"; kind = sys.argv[1]; O = D / f"gx_{kind}"; O.mkdir(exist_ok=True)
s = pd.read_parquet(D / "gate_names.parquet"); s = s[~s.in_panel & (s.contract_type.isna() | (s.contract_type == ""))] if kind == "crypto" else s[s.contract_type.isin(["stocks", "indices"])]; names = sorted(set(s.coin)); print(kind, len(names), flush=True)
def get(q):
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.gateio.ws/api/v4/futures/usdt/" + q, headers={"User-Agent": "paper-research-reader"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return []
            time.sleep(8 * (k + 1))
        except OSError: time.sleep(8 * (k + 1))
    return None
for i, c in enumerate(names):
    f = O / f"{c}.parquet"; n = urllib.parse.quote(c)
    if f.exists(): continue
    a, b, r = get(f"contract_stats?contract={n}_USDT&interval=1d&limit=2000"), get(f"candlesticks?contract={n}_USDT&interval=1d&limit=2000"), get(f"funding_rate?contract={n}_USDT&limit=1000")
    if a is None or b is None: print("gave up", c, flush=True); continue
    if not b and not a: print("nothing", c, flush=True); continue
    y = pd.DataFrame(b or [], columns=["o", "v", "t", "c", "l", "h", "sum"]).apply(pd.to_numeric, errors="coerce"); y.index = pd.to_datetime(y.pop("t"), unit="s")   # Gate drops the candles of many dead perps but keeps their statistics, mark price included
    if a: x = pd.DataFrame(a).apply(pd.to_numeric, errors="coerce"); x.index = pd.to_datetime(x.pop("time"), unit="s"); y = y.join(x[[k for k in x.columns if k not in y.columns]], how="outer")
    if r: q = pd.DataFrame(r).apply(pd.to_numeric, errors="coerce"); y["funding"] = q.groupby(pd.to_datetime(q.t, unit="s").dt.normalize()).r.sum()
    y.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").rename(f)
    if i % 50 == 0: print(i, c, len(a), len(b), len(r or []), flush=True)
    time.sleep(.3)
print("done", len(list(O.glob("*.parquet"))), flush=True)

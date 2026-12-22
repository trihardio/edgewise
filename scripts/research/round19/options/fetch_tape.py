"""Hourly trade bars of every expired Deribit BTC/ETH option that expired on a Friday, 2019-2026, from the public chart
endpoint (it serves expired contracts; the trade-print endpoint only starts 2024-11-21). REAL traded prices, in coin.
Keeps hours with volume. One parquet per coin and expiry in data/tape/. Restartable."""
import json, sys, threading, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; T = H / "data/tape"; T.mkdir(parents=True, exist_ok=True)
URL = "https://history.deribit.com/api/v2/public/get_tradingview_chart_data?"
RATE = 9.0; lock = threading.Lock(); nxt = [0.0]

def bars(name, a, b):
    q = urllib.parse.urlencode(dict(instrument_name=name, start_timestamp=a, end_timestamp=b, resolution="60"))
    for k in range(8):
        with lock:
            w = max(0.0, nxt[0] - time.time()); nxt[0] = max(nxt[0], time.time()) + 1 / RATE
        time.sleep(w)
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(URL + q, headers={"User-Agent": "research"}), timeout=60).read())
            if "result" not in r: raise RuntimeError(str(r)[:200])
            r = r["result"]; r.pop("status", None); d = pd.DataFrame(r)
            if not len(d): return None
            d = d[d.volume > 0][["ticks", "open", "high", "low", "close", "volume", "cost"]]
            return d.assign(name=name) if len(d) else None
        except Exception as e:
            if k == 7: print("FAIL", name, repr(e)[:150], flush=True); raise
            time.sleep(3 * (k + 1))

def main(coin, y0, y1):
    I = pd.read_parquet(H / f"data/inst_{coin}.parquet"); I = I[(I.exp.dt.day_of_week == 4) & (I.exp >= f"{y0}-01-01") & (I.exp < f"{y1}-01-01") & (I.exp < pd.Timestamp.now("UTC"))]
    px = pd.read_csv(H / f"../../round14/w3_options/cache/perp_1h_{coin}.csv", index_col=0, parse_dates=True).iloc[:, 0]
    for exp, g in sorted(I.groupby("exp"), reverse=True):
        f = T / f"{coin}_{exp.date()}.parquet"
        if f.exists(): continue
        s = px[exp - pd.Timedelta(days=45):exp]
        if len(s): g = g[(g.strike > s.min() * 0.55) & (g.strike < s.max() * 1.7)]
        jobs = [(r.instrument_name, int(max(r.cre, exp - pd.Timedelta(days=100)).timestamp() * 1000), int(exp.timestamp() * 1000)) for r in g.itertuples()]
        with ThreadPoolExecutor(6) as ex: out = [x for x in ex.map(lambda j: bars(*j), jobs) if x is not None]
        if out: pd.concat(out).to_parquet(f)
        print(f.stem, len(jobs), sum(map(len, out)), flush=True)

if __name__ == "__main__": main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))

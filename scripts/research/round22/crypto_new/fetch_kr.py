"""Kraken Futures analytics by coin. `fetch_kr.py day` = daily series for every Binance-perp coin name; `fetch_kr.py hour` = hourly forced liquidations. Delisted contracts still answer."""
import json, sys, time, urllib.error, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
from base import D, Pan
K = D / "kr"; K.mkdir(exist_ok=True); A = {"BTC": "XBT"}
def g(sym, typ, since, iv):
    for k in range(5):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://futures.kraken.com/api/charts/v1/analytics/{sym}/{typ}?since={since}&interval={iv}", headers={"User-Agent": "paper-research-reader"}), timeout=40)).get("result") or {}
            time.sleep(.25); return r
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return {}
            time.sleep(10 * (k + 1))
        except OSError: time.sleep(10 * (k + 1))
    raise SystemExit(f"gave up {sym} {typ}")
coins = sorted(set(Pan("2022-01-01").coin))
if sys.argv[1] == "day":
    for i, c in enumerate(coins):
        p = K / f"{c}.parquet"; no = K / f"{c}.none"
        if p.exists() or no.exists(): continue
        s = f"PF_{A.get(c, c)}USD"; r = g(s, "liquidation-volume", 1577836800, 86400)
        if not r.get("timestamp"): no.touch(); continue
        x = {"liq": pd.Series(r["data"], r["timestamp"], dtype=float)}
        r = g(s, "aggressor-differential", 1577836800, 86400); x["agg"] = pd.Series(r["data"], r["timestamp"], dtype=float)
        r = g(s, "trade-volume", 1577836800, 86400); x["vol"] = pd.Series(r["data"], r["timestamp"], dtype=float)
        r = g(s, "open-interest", 1577836800, 86400)
        if r.get("timestamp"): x["oi"] = pd.Series([float(q[3]) for q in r["data"]], r["timestamp"])
        r = g(s, "long-short-info", 1577836800, 86400)
        if r.get("timestamp"): x["nl"] = pd.Series(r["data"]["longCount"], r["timestamp"], dtype=float); x["ns"] = pd.Series(r["data"]["shortCount"], r["timestamp"], dtype=float)
        x = pd.DataFrame(x); x.index = pd.to_datetime(x.index, unit="s"); x.to_parquet(p)
        if i % 50 == 0: print(i, c, len(x), flush=True)
else:
    H = D / "kr_h"; H.mkdir(exist_ok=True)
    for i, p in enumerate(sorted(K.glob("*.parquet"))):
        q = H / p.name
        if q.exists(): continue
        x = pd.read_parquet(p, columns=["liq", "vol"]); x = x[x.vol > 0]
        if not len(x): continue
        t, end, out = int(x.index[0].timestamp()), int(x.index[-1].timestamp()) + 86400, []
        while t < end:
            r = g(f"PF_{A.get(p.stem, p.stem)}USD", "liquidation-volume", t, 3600)
            if not r.get("timestamp"): break
            out.append(pd.Series(r["data"], r["timestamp"], dtype=float)); n = r["timestamp"][-1] + 3600
            if n <= t: break
            t = n
        if out: y = pd.concat(out); y = y[~y.index.duplicated()].to_frame("liq"); y.index = pd.to_datetime(y.index, unit="s"); y.to_parquet(q)
        if i % 20 == 0: print(i, p.stem, flush=True)
print("done", len(list(K.glob("*.parquet"))), flush=True)

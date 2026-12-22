"""Yahoo daily bars with dividends; one parquet per symbol. Restartable."""
import json, time, urllib.request, urllib.parse, urllib.error, pathlib, pandas as pd
H = pathlib.Path(__file__).parent / "data"
def chart(sym, p1=631152000, p2=1800000000):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?period1={p1}&period2={p2}&interval=1d&events=div%2Csplit"
    for k in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"]
            break
        except urllib.error.HTTPError as e:
            if e.code in (404, 400): return None
            time.sleep(5 * (k + 1))
        except Exception: time.sleep(3)
    else: return None
    if not r or "timestamp" not in r[0]: return None
    r = r[0]; q = r["indicators"]["quote"][0]; ix = pd.to_datetime(pd.Series(r["timestamp"]) + r["meta"].get("gmtoffset", 0), unit="s").dt.normalize()
    d = pd.DataFrame({k: q.get(k) for k in ("open", "high", "low", "close", "volume")}, index=ix)
    d["adj"] = r["indicators"].get("adjclose", [{}])[0].get("adjclose", d["close"].values)
    dv = r.get("events", {}).get("dividends", {}); d["div"] = 0.0
    for x in dv.values():
        t = pd.to_datetime(x["date"] + r["meta"].get("gmtoffset", 0), unit="s").normalize()
        if t in d.index: d.loc[t, "div"] += x["amount"]
    d = d[~d.index.duplicated(keep="last")]; d.attrs = {}
    return d
def get(sym, sub, pause=0.25):
    p = H / sub; p.mkdir(exist_ok=True); f = p / (sym.replace("=", "_").replace("^", "_") + ".parquet"); m = f.with_suffix(".none")
    if f.exists(): return pd.read_parquet(f)
    if m.exists(): return None
    d = chart(sym); time.sleep(pause)
    if d is None or len(d) < 30: m.touch(); return None
    d.to_parquet(f); return d

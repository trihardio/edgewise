"""Small Yahoo reader, one request at a time, honest user agent. day(sym) -> frame open high low close volume adj div split, cached in data/yh/."""
import gzip, http.client, json, time, urllib.parse, pathlib, pandas as pd
H = pathlib.Path(__file__).parent / "data" / "yh"; H.mkdir(parents=True, exist_ok=True); con = [None]
def ask(path):
    """status, body over one kept-open connection: on this weak link opening a new one is most of the time"""
    if con[0] is None: con[0] = http.client.HTTPSConnection("query1.finance.yahoo.com", timeout=40)
    con[0].request("GET", path, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}); r = con[0].getresponse(); b = r.read()
    return r.status, gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b
def day(sym, p1=631152000, pause=.4):
    f = H / (urllib.parse.quote(sym, safe="") + ".parquet"); no = f.with_suffix(".none")
    if f.exists(): return pd.read_parquet(f)
    if no.exists(): return None
    u = f"/v8/finance/chart/{urllib.parse.quote(sym)}?period1={p1}&period2=1798000000&interval=1d&events=div%2Csplit"
    for k in range(10):
        try:
            c, b = ask(u)
            if c in (400, 404, 422): no.touch(); return None
            if c == 200: r = json.loads(b)["chart"]["result"]; break
            print(sym, c, flush=True); time.sleep(20 * (k + 1))
        except Exception: con[0] = None; time.sleep(3 * (k + 1))
    else: print("gave up", sym, flush=True); return None
    time.sleep(pause)
    if not r or "timestamp" not in r[0]: no.touch(); return None
    r = r[0]; q = r["indicators"]["quote"][0]; off = r["meta"].get("gmtoffset", 0); ix = pd.to_datetime(pd.Series(r["timestamp"]) + off, unit="s").dt.normalize()
    d = pd.DataFrame({k: q.get(k) for k in ("open", "high", "low", "close", "volume")}, index=pd.DatetimeIndex(ix)); d["adj"] = r["indicators"].get("adjclose", [{}])[0].get("adjclose", d["close"].values); d["div"] = 0.0; d["split"] = 0.0
    for kind, col in (("dividends", "div"), ("splits", "split")):
        for x in r.get("events", {}).get(kind, {}).values():
            t = pd.to_datetime(x["date"] + off, unit="s").normalize()
            if t in d.index: d.loc[t, col] = x["amount"] if col == "div" else x["numerator"] / x["denominator"]
    d = d[~d.index.duplicated(keep="last")]; d.index.name = "d"; t = f.with_suffix(".part"); d.to_parquet(t); t.rename(f); return d
if __name__ == "__main__":
    import sys
    for s in sys.argv[1:]:
        t = time.time(); d = day(s); print(s, None if d is None else (len(d), str(d.index[0].date()), str(d.index[-1].date()), int((d.close.diff() == 0).sum())), round(time.time() - t, 1), flush=True)

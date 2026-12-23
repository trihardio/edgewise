"""Commodities, foreign-listed relatives and world markets from Yahoo's chart feed, one parquet a ticker."""
import pathlib, time, requests, pandas as pd, sys
D = pathlib.Path(__file__).resolve().parent / "data/world"; D.mkdir(parents=True, exist_ok=True)
T = "ZW=F ZC=F ZM=F CC=F KC=F CT=F DX-Y.NYB ^TNX 000001.SS".split()
s = requests.Session(); s.headers["User-Agent"] = "paper-research-reader"
for t in T:
    f = D / (t.replace("=", "_").replace("^", "_") + ".parquet")
    if f.exists(): continue
    for k in range(4):
        try:
            r = s.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}", params=dict(period1=1072915200, period2=1798200000, interval="1d", events="div,split"), timeout=40)
            j = r.json()["chart"]["result"]
            if not j: print(t, "none"); break
            j = j[0]; q = j["indicators"]["quote"][0]; off = j["meta"]["gmtoffset"]
            d = pd.DataFrame({"date": pd.to_datetime(pd.Series(j["timestamp"]) + off, unit="s").dt.normalize(), "open": q["open"], "close": q["close"], "volume": q["volume"], "adj": j["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])}).dropna(subset=["close"]).drop_duplicates("date", keep="last")
            d.to_parquet(f); print(t, len(d), d.date.iloc[0].date(), d.date.iloc[-1].date(), flush=True); break
        except Exception as e: print(t, type(e).__name__, getattr(locals().get("r"), "status_code", ""), flush=True); time.sleep(5 * (k + 1))
    time.sleep(1)

"""Hedge instruments: daily bars from Yahoo's chart feed (EIDO = iShares MSCI Indonesia, IDX = VanEck Indonesia, EEM), dividends included in `adj`."""
import pathlib, time, requests, pandas as pd
D = pathlib.Path(__file__).resolve().parent / "data"; s = requests.Session(); s.headers["User-Agent"] = "paper-research-reader"
for t in ("EIDO", "IDX", "EEM", "IDR=X"):
    r = s.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}", params=dict(period1=1230768000, period2=1798200000, interval="1d", events="div,split"), timeout=40); j = r.json()["chart"]["result"][0]; q = j["indicators"]["quote"][0]
    d = pd.DataFrame({"date": pd.to_datetime(pd.Series(j["timestamp"]) + j["meta"]["gmtoffset"], unit="s").dt.normalize(), "open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"], "adj": j["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])}).dropna(subset=["close"]).drop_duplicates("date", keep="last").set_index("date")
    d.to_parquet(D / f"w_{t.replace('=', '_')}.parquet"); c = d.close.pct_change(); g = d.groupby(d.index.year)
    print(t, len(d), d.index[0].date(), d.index[-1].date(), "flat days by year", (c == 0).groupby(d.index.year).mean().round(2).to_dict(), "jumps >12%", int((c.abs() > .12).sum()), "zero volume", int((d.volume == 0).sum()), "return a year with dividends", (100 * (g.adj.last() / g.adj.first() - 1)).round(0).astype(int).to_dict()); time.sleep(3)

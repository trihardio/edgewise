"""Crash Net on December 2026, after the test's data end: own 15-minute bars and funding for the most traded coins, joined to the panel,
then the same build and simulation. Usage: cn_dec.py fetch | cn_dec.py run   (between them: CN_DEC=1 cn_build.py)"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

from cn_build import D, R

P = R / "round16/p2_data/binance"
X = D / "dec"
START, DEC1, END = (pd.Timestamp(d, tz="UTC") for d in ("2026-08-15", "2026-12-01", "2026-12-24"))
ms = lambda t: int(t.timestamp() * 1000)


def get(u):
    for n in range(6):
        time.sleep(.25 + 5 * n)
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=":/?&=%"), headers={"User-Agent": "paper-research-reader"}), timeout=30))
        except urllib.error.HTTPError:
            raise
        except Exception as e:  # the line drops now and then
            err = e
    raise err


def fetch():
    for k in ("1h", "15m", "funding"):
        (X / k).mkdir(parents=True, exist_ok=True)
    vol = {}
    for f in sorted((P / "1h").glob("*USDT.parquet")):
        d = pd.read_parquet(f, columns=["quote_volume"]).quote_volume["2026-11-17":]
        if len(d) and d.iloc[-1] > 0:
            vol[f.stem] = d.resample("D").sum().median()
    pick, bad = pd.Series(vol).sort_values(ascending=False).head(190).index, []
    for s in pick:
        try:
            k = []
            for a in (DEC1, DEC1 + pd.Timedelta(days=15)):
                b = min(a + pd.Timedelta(days=15), END)
                k += get(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=15m&startTime={ms(a)}&endTime={ms(b) - 1}&limit=1500")
            q = pd.DataFrame([[float(b[i]) for i in (1, 2, 3, 4, 7)] for b in k], index=pd.to_datetime([b[0] for b in k], unit="ms", utc=True),
                             columns=["open", "high", "low", "close", "quote_volume"])
            o = pd.read_parquet(P / f"15m/{s}.parquet", columns=list(q.columns)).loc[START:]
            m = pd.concat([o, q.set_axis(q.index.astype(o.index.dtype))])
            m.to_parquet(X / f"15m/{s}.parquet")
            m.resample("h").agg({"open": "first", "high": "max", "low": "min", "close": "last", "quote_volume": "sum"}).to_parquet(X / f"1h/{s}.parquet")
            r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}&startTime={ms(DEC1)}&limit=1000")
            pd.DataFrame({"rate": [float(z["fundingRate"]) for z in r]}, index=pd.to_datetime([z["fundingTime"] for z in r], unit="ms", utc=True)).to_parquet(X / f"funding/{s}.parquet")
        except Exception as e:
            bad.append((s, str(e)[:40]))
    print(len(pick), "coins asked, failed", len(bad), bad[:6])


def run():
    import cn_sim as S
    S.DAYS = pd.date_range("2020-01-01", "2026-12-25", freq="D", tz="UTC")
    S.N = len(S.DAYS)
    B = S.Book("dec")
    Y = pd.DataFrame({str(g): B.run(g) for g in S.GRID})["2026-12-01":"2026-12-23"]
    t, a = (1 + Y).prod() - 1, Y.mean(axis=1)
    live = str(((5, 7, 10, 14), 1, 20, 1, 0))
    print("December 1 to 23: average of 384 %+.2f%%" % (100 * ((1 + a).prod() - 1)), "| versions %+.1f to %+.1f, above zero %d" % (100 * t.min(), 100 * t.max(), (t > 0).sum()),
          "| live version (5/7/10/14, 1 h, 20 coins, target) %+.2f%%" % (100 * t[live]), "| fills", B.n)
    print("days", {str(k.date())[5:]: round(100 * float(v), 2) for k, v in a[a.abs() > .0005].items()})


if __name__ == "__main__":
    {"fetch": fetch, "run": run}[sys.argv[1]]()

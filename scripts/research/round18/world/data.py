"""Fetch daily ETF bars (Yahoo) and FRED rates. Design and sealed parts go to separate files, so design code never
loads a bar after 2017-12-31. Usage: data.py design | sealed   (sealed only after FREEZE.md exists)"""
import io
import sys
import urllib.request
from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).parent
SEAL = "2018-01-01"
# one block per asset class; membership fixed here before any result
EQ = ["SPY", "QQQ", "IWM", "EFA", "EEM", "EWJ"]
BD = ["TLT", "IEF", "LQD", "TIP"]
CM = ["GLD", "SLV", "USO", "DBA", "DBB", "UNG"]
FX = ["UUP", "FXE", "FXY", "FXB", "FXA", "FXC"]
RE = ["VNQ"]
SECT = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
CTRY = ["EWA", "EWC", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL", "EWM", "EWN", "EWP", "EWQ", "EWS", "EWU", "EWW", "EWD", "EWO", "EWY", "EWZ", "EWT"]
SHORT = ["SHY", "BIL"]
VOL = ["^VIX", "^VIX3M", "^GSPC", "^JKSE"]
RATES = ["DTB3", "DGS10", "DGS2", "IR3TIB01EZM156N", "IR3TIB01JPM156N", "IR3TIB01GBM156N", "IR3TIB01AUM156N", "IR3TIB01CAM156N"]


def fred(s):
    req = urllib.request.Request(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(req, timeout=60).read()), na_values=".")
    d.columns = ["date", s]
    return d.set_index(pd.to_datetime(d["date"]))[s].astype(float)


if __name__ == "__main__":
    part = sys.argv[1]
    if part == "sealed":
        assert (HERE / "FREEZE.md").exists(), "freeze first"
    # the sealed file starts one year early: signals need warm-up bars
    a, b = ("1993-01-01", SEAL) if part == "design" else ("2015-06-01", "2026-12-01")
    names = sorted(set(EQ + BD + CM + FX + RE + SECT + CTRY + SHORT + VOL))
    raw = yf.download(names, start=a, end=b, auto_adjust=False, actions=False, progress=False, threads=4)
    out = {f: raw[f].astype(float) for f in ("Open", "High", "Low", "Close", "Adj Close", "Volume")}
    for f, d in out.items():
        d.index = pd.to_datetime(d.index).tz_localize(None)
        d.to_parquet(HERE / f"cache/{part}_{f.replace(' ', '')}.parquet")
    r = pd.concat([fred(s) for s in RATES], axis=1)
    r.loc[a:pd.Timestamp(b) - pd.Timedelta(days=1)].to_parquet(HERE / f"cache/{part}_rates.parquet")
    c = out["Adj Close"]
    print(part, c.shape, c.index[0].date(), c.index[-1].date(), "missing:", [n for n in names if c[n].notna().sum() == 0])

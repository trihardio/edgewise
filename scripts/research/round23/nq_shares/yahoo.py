"""Yahoo: hourly bars of foreign indices (730 days, its limit), daily bars, dividends of the four funds, and the delay Yahoo states for each quote."""
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

D = Path(__file__).resolve().parent / "data" / "yh"
H = {"N225": "^N225", "GDAXI": "^GDAXI", "HSI": "^HSI", "FTSE": "^FTSE", "FCHI": "^FCHI", "KS11": "^KS11", "AXJO": "^AXJO", "TWII": "^TWII", "BSESN": "^BSESN", "NSEI": "^NSEI",
     "HSCE": "^HSCE", "SHA": "000300.SS", "NKD": "NKD=F", "T1321": "1321.T", "HK2800": "2800.HK", "EXS1": "EXS1.DE", "STOXX": "^STOXX50E", "BVSP": "^BVSP", "MXX": "^MXX", "GSPTSE": "^GSPTSE", "STI": "^STI"}
for k, s in H.items():
    f = D / f"{k}_1h.parquet"
    if not f.exists():
        d = yf.Ticker(s).history(period="730d", interval="1h", auto_adjust=False)
        if len(d):
            d.to_parquet(f)
        print(k, len(d), d.index.min(), d.index.max(), flush=True)
    f = D / f"{k}_1d.parquet"
    if not f.exists():
        d = yf.Ticker(s).history(start="2016-01-01", interval="1d", auto_adjust=False)
        if len(d):
            d.to_parquet(f)
for s in ("QQQ", "SPY", "QQQM", "SPYM"):
    f = D / f"{s}_1d.parquet"
    if not f.exists():
        d = yf.Ticker(s).history(start="2016-06-01", interval="1d", auto_adjust=False)
        d.to_parquet(f)
        print(s, len(d), (d.Dividends > 0).sum(), flush=True)
for s in ("QQQ", "SPY", "QQQM", "SPYM", "NQ=F", "MNQ=F", "ES=F", "MES=F", "^NDX", "^GSPC", "^N225", "^GDAXI", "^HSI"):
    try:
        i = yf.Ticker(s).info
        print(s, i.get("quoteSourceName"), i.get("exchangeDataDelayedBy"), i.get("bid"), i.get("ask"), i.get("marketState"), i.get("regularMarketPrice"))
    except Exception as e:
        print(s, str(e)[:100])

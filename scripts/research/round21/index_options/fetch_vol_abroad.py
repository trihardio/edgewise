"""Volatility ETPs outside the US and US volatility ETPs with real history (Yahoo): fresh markets for the box."""
from pathlib import Path
import pandas as pd, yfinance as yf, time
H = Path(__file__).resolve().parent; o = []
for t in "2035.T 1552.T LVO.MI LVO.PA LVOL.PA VSXX.DE VXX VXX.B VIXY SVXY SVIX UVXY VIXM VXZ ZIV XIV VMIN ^VIX ^V2TX V2TX.DE ^JNIV ^NKVI.OS ^VHSI ^INDIAVIX ^AXVI 2800.HK ^N225 1306.T ^STOXX50E ^NSEI IWM QQQ SMH EEM".split():
    try:
        d = yf.Ticker(t).history(start="2004-01-01", auto_adjust=False)[["Open", "Close", "Adj Close", "Volume"]]
        if len(d) == 0: print(t, "none"); continue
        d.index = d.index.tz_localize(None); print(t, d.index[0].date(), d.index[-1].date(), len(d), "flat days", int((d.Close.diff() == 0).sum()), "biggest", d["Adj Close"].pct_change().abs().max().round(2)); o.append(d.assign(t=t))
    except Exception as e: print(t, "error", str(e)[:50])
    time.sleep(.5)
pd.concat(o).to_parquet(H / "data/volpx.parquet")

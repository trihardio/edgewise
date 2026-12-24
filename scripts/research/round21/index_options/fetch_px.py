"""Split-adjusted closes and dividends for the stocks and ETFs of the dispersion test (Yahoo)."""
import sys, time
from pathlib import Path
import pandas as pd, yfinance as yf
H = Path(__file__).resolve().parent
T = "SPY DIA XLK XLF XLE XLV XLI XLP XLU XLB XLY MSFT AAPL AMZN META BRK-B JPM GOOGL JNJ V PG XOM MA UNH INTC VZ HD CVX MRK PFE T CSCO WFC BAC KO BA DIS NVDA CMCSA PEP WMT C".split()
o = []
for t in T:
    d = yf.Ticker(t).history(start="1998-12-01", auto_adjust=False, actions=True)[["Close", "Dividends", "Stock Splits"]]; d.index = d.index.tz_localize(None); o.append(d.assign(t=t)); time.sleep(.5)
x = pd.concat(o); x.to_parquet(H / "data/px.parquet"); print(x.groupby("t").apply(lambda g: (g.index[0].date(), g.index[-1].date(), len(g), int((g["Stock Splits"] > 0)["2019":].sum()), int((g.Close <= 0).sum()))).to_string())

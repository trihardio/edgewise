"""Daily bars and dividends of the funds from Yahoo (official closes), one request a fund."""
import time, yfinance as yf
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
for s in "IWM TLT USO XLF XLE EEM SLV HYG FXI SMH GLD QQQ SPY".split():
    p = D / f"yh_{s}.parquet"
    if p.exists(): continue
    d = yf.Ticker(s).history(start="2016-12-01", auto_adjust=False)[["Open", "High", "Low", "Close", "Dividends", "Stock Splits"]]; d.index = d.index.tz_localize(None).normalize(); d.to_parquet(p); print(s, len(d), d.index[0].date(), d.index[-1].date(), round(d.Close.iloc[-1], 2), int((d["Stock Splits"] > 0).sum()), flush=True); time.sleep(2)

"""TWM and IWM from Yahoo with real payouts and splits: an independent check of the lab's fund values, whose payouts it guessed from the size of a drop."""
import pathlib, yfinance as yf
ME = pathlib.Path(__file__).resolve().parent
for s in ("TWM", "IWM"):
    d = yf.Ticker(s).history(start="2013-12-01", end="2026-12-25", auto_adjust=False, actions=True); d.index = d.index.tz_localize(None); d.to_parquet(ME / f"data/{s}.parquet")
    print(s, len(d), d.index[[0, -1]].tolist(), "payouts", int((d["Dividends"] > 0).sum()), "splits", d[d["Stock Splits"] > 0]["Stock Splits"].to_dict(), "zero volume days", int((d["Volume"] == 0).sum()), "dollars a day", round(float((d["Close"] * d["Volume"]).tail(250).median() / 1e6), 1))

import env, yfinance as yf, pandas as pd
d = yf.download(["SPY", "QQQ", "IWM", "^JKSE", "^TWII", "BTC-USD"], start="2009-12-01", auto_adjust=True, progress=False, threads=1)["Close"]
d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize(); d.to_parquet(env.HERE / "data" / "index.parquet")
print(d.notna().groupby(d.index.year).sum().tail(6).to_csv(sep=" ")); print(d.tail(3).round(1).to_csv(sep=" "))

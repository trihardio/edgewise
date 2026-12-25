import env, yfinance as yf, pandas as pd
d = yf.download("^IRX", start="2009-12-01", progress=False)["Close"]; d.columns = ["irx"]; d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize(); d.to_parquet(env.HERE / "data" / "irx.parquet")
print(d.groupby(d.index.year).irx.mean().round(2).to_dict())
i = pd.read_parquet(env.HERE / "data" / "index.parquet"); print(i.notna().groupby(i.index.year).sum().tail(6)); print(i.pct_change(fill_method=None).abs().max().round(3).to_dict())

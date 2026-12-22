import json, yfinance as yf, pandas as pd, warnings; warnings.filterwarnings("ignore")
m = [x["symbol"][:-4] for x in json.load(open("data/tradfi/meta.json")) if x["underlyingType"] == "EQUITY" and x["quoteAsset"] == "USDT"]
d = yf.download(m, start="2012-01-01", auto_adjust=True, progress=False, threads=4)
for k in ("Open", "Close", "Volume"): d[k].astype("float32").to_parquet(f"data/us_{k}.parquet")
c = d["Close"]; print(c.shape, c.notna().any().sum(), [k for k in c if c[k].isna().all()][:20])

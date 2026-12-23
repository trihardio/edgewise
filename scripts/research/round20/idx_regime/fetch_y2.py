import time, pathlib, pandas as pd, yfinance as yf
D = pathlib.Path(__file__).resolve().parent / "data"
for k in ("EWJ", "EWS", "EWH", "VNM", "MCHI", "ASHR", "PHP=X", "VND=X", "HKD=X", "JPY=X", "AAXJ"):
    p = D / "y" / (k.replace("=", "-") + ".parquet")
    for i in range(4):
        if p.exists(): break
        try:
            h = yf.Ticker(k).history(start="1995-01-01", auto_adjust=False, actions=False); assert len(h) > 50; h.index = pd.to_datetime(h.index).tz_localize(None).normalize().astype("datetime64[ns]"); h.astype("float64").to_parquet(p); print(k, len(h), str(h.index[0])[:10], flush=True)
        except Exception as e: print(k, str(e)[:50], flush=True); time.sleep(6)
        time.sleep(1.2)

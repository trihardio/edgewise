import pandas as pd
def r17(k):
    q=pd.read_parquet(f"scripts/research/round17/data/{k}.parquet"); q.index=pd.to_datetime(q.index,utc=True)
    q=q[[c for c in q.columns if str(c).lower().startswith("binance:")]]; q.columns=[str(c).split(":")[1] for c in q.columns]
    assert "BTCUSDT" in q.columns; return q

import pandas as pd, os
R="scripts/research/"
for f in ("round16/p2_data/binance/1h/SOLUSDT.parquet","round16/p2_data/binance/funding/SOLUSDT.parquet"):
    x=pd.read_parquet(R+f); print(f[-30:],x.shape,x.index.dtype,x.columns.tolist()); print(x.tail(2).to_string())
x=pd.read_parquet("data/cache/binance_vision/premium_1h/SOLUSDT.parquet"); print("prem",x.shape,x.index[:1]); print(x.tail(2).to_string())
x=pd.read_parquet("data/cache/binance_vision/spot_1h/SOLUSDT.parquet"); print("spot",x.shape); print(x.tail(2).to_string())
for k in "fps":
    x=pd.read_parquet(R+f"round19/ml_crypto/data/dec_{k}.parquet"); print(k,x.shape); print(x.tail(2).to_string())
r=pd.read_parquet(R+"round16/p2_data/pit_rank.parquet"); r=r[r.exchange=="binance"]; r["y"]=r.month.dt.year; print(r[r["rank"]<=100].groupby("y").symbol.nunique().to_dict())
s=set(r[r["rank"]<=100].symbol); p={f[:-8] for f in os.listdir("data/cache/binance_vision/premium_1h")}; print("top100 ever",len(s),"no premium file",len(s-p),sorted(s-p)[:15])

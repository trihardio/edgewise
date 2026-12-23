import pandas as pd, numpy as np, json
R="scripts/research/round19/frontier/data/"
F=pd.read_parquet("scripts/research/round20/carry/data/tf_fund.parquet")
for s in ("EWYUSDT","NATGASUSDT","UNITREEUSDT","CLUSDT","SKHYNIXUSDT","SAMSUNGUSDT"):
    x=F[s].tail(45)*1e4; print(s,x.round(0).astype(int).tolist())
d=pd.read_parquet(R+"tradfi/EWYUSDT.parquet"); f=d.fund.dropna(); print((f.tail(20)*1e4).round(1).to_dict().__repr__()[:900])
h=json.load(open(R+"hip3/xyz_AAPL.json")); print(type(h), (h if isinstance(h,list) else list(h.items()))[:2].__repr__()[:300], len(h))
u=pd.read_parquet(R+"us_Close.parquet"); print(u.shape,u.index[0],u.index[-1],[c for c in u.columns][:8], "EWY" in u)

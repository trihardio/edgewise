"""Where my earnings yield and the lab's differ: which is right."""
import pandas as pd, numpy as np, pathlib
W=pathlib.Path(__file__).resolve().parent; RR=W.parents[1]
m=pd.read_parquet(W/"data/ev.parquet"); e=pd.read_parquet(RR/"round21/idx_reports/data/events.parquet"); print([c for c in e.columns if c in("sh","mc","eps","q_ni","shares","ni","fx","mcap","v20","t","time")])
x=m.merge(e[["code","year","per","q4_p"]],on=["code","year","per"]); x=x[(x.v20>=1.5e9)&x.ey.notna()&x.q4_p.notna()]; r=x.q4_p/x.ey
print("liquid",len(x),"ratio quantiles",r.quantile([.01,.05,.1,.25,.5,.75,.9,.95,.99]).round(3).to_dict()); b=(x.q4_p-x.ey.clip(-1,1)).abs()>.02; print("differ >.02",b.sum(),x[b].groupby("year").size().to_dict(),"USD share",x[b].fx.gt(1).mean().round(2)); s=np.sign(x.q4_p)!=np.sign(x.ey); print("sign differs",(s&(x.ey.abs()>.005)).sum())
print(x[b].sample(12,random_state=1)[["code","year","per","ey","q4_p","qni","mv","fx"]].to_string())

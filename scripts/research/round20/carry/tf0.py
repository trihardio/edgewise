"""Stock and commodity perps on Binance: what does funding pay by month and name?"""
import pandas as pd, numpy as np, glob, os
R="scripts/research/round19/frontier/data/"
fs=sorted(glob.glob(R+"tradfi/*.parquet")); d=pd.read_parquet(fs[1]); print(d.tail(3).to_string()); print(d.index[0] if not isinstance(d.index,pd.RangeIndex) else d.iloc[0].to_dict())
rows=[]; F={}; Q={}
for f in fs:
    d=pd.read_parquet(f); s=os.path.basename(f)[:-8]
    if "t" in d: d=d.set_index(pd.to_datetime(d.t,unit="ms",utc=True) if d.t.dtype!="O" else d.t)
    c=[x for x in d if "fund" in x][0]; q=[x for x in d if "q" in x][0]
    F[s]=d[c].fillna(0).resample("D").sum(); Q[s]=d[q].resample("D").sum()
F=pd.DataFrame(F); Q=pd.DataFrame(Q); F.to_parquet("scripts/research/round20/carry/data/tf_fund.parquet"); print(F.shape,F.index[0],F.index[-1])
F=F.where(Q.notna()&(Q>0))
m=F.resample("ME").mean()*36500; print("median name, %/yr by month"); print(m.median(axis=1).round(1).to_dict().values()); print("mean", m.mean(axis=1).round(1).tolist()); print("n",F.resample("ME").count().gt(5).sum(axis=1).tolist())
a=(F.tail(90).mean()*36500).round(0); v=Q.tail(30).median()/1e6; z=pd.DataFrame(dict(f90=a,f30=(F.tail(30).mean()*36500).round(0),mv=v.round(0),n=F.count())).sort_values("f90")
print(z[z.mv>=3].head(14).T.to_string()); print(z[z.mv>=3].tail(14).T.to_string()); print((z.mv>=3).sum())

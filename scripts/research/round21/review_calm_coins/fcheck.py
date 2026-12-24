import sys;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
import pandas as pd,numpy as np
from r17 import r17
R="scripts/research/round21/review_calm_coins/data/"
IX=pd.date_range(pd.Timestamp("2020-01-01",tz="UTC"),pd.Timestamp("2026-12-22",tz="UTC"))
rd=lambda k:pd.read_parquet(R+k+".parquet")
a=rd("fund"); print("mine",a.index[:2],a.index.is_unique); q=r17("fund_pnl"); print("r17",q.index[:2],q.index.is_unique)
a=a.reindex(IX); C=rd("close").reindex(IX); four=["BTCUSDT","DOGEUSDT","ETHUSDT","SOLUSDT"]
def cmp(n,q):
    q=q.groupby(level=0).sum(min_count=1)
    for s in(-1,0,1):
        z=q.reindex(IX).shift(s); print(n,s,[round(a[c].corr(z[c]),4) for c in four])
cmp("fund_pnl",q); mf=pd.read_parquet("data/cache/miner_all/funding.parquet"); mf.index=pd.to_datetime(mf.index,utc=True)
z=q.groupby(level=0).sum(min_count=1).reindex(IX)
for s in(-1,0,1): print("miner vs r17",s,[round(z[c].corr(mf[c].reindex(IX).shift(s)),4) for c in four])
k=a.columns.intersection(z.columns); d=(a[k]-z[k]).abs(); print("funding differs >1bp:",int((d>1e-4).sum().sum()),"of",int(d.notna().sum().sum()),"traded days without funding",{y:int(v) for y,v in ((C[k].notna()&a[k].isna()&z[k].isna()).sum(axis=1).groupby(IX.year).sum()).items()})
q=r17("close").reindex(IX); k=C.columns.intersection(q.columns); d=(C[k]/q[k]-1).abs(); print("close differs >0.1%:",int((d>1e-3).sum().sum()),"of",int(d.notna().sum().sum()),"only in r17",len(set(q.columns)-set(C.columns)),"not in r17",len(set(C.columns)-set(q.columns)))
O,H,L,qv,nb=[rd(x).reindex(IX) for x in("open","high","low","qv","nb")]; y=IX.year; ys=lambda b:{int(i):int(v) for i,v in b.sum(axis=1).groupby(y).sum().items()}
r=C/C.shift(1)-1; print("flat bars",ys(H==L),"\nshort days",ys((nb<20)&nb.notna()),"\nup >100%",ys(r>1),"\nopen gap >10%",ys((O/C.shift(1)-1).abs()>.1))
g=((O/C.shift(1)-1).abs()>.1).stack(); print([(str(i[0].date()),i[1]) for i in g[g].index][:30])

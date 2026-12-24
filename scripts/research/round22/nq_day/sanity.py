"""Year-by-year checks of the grids, and where each contract change sits."""
import numpy as np, pandas as pd, sys
from lib import G, B0, NB, D, expiry_weeks
ew=expiry_weeks()
for t in ("NQ","ES","RTY","DOW"):
    g=G(t); y=g.days.year; c=g.close; o=g.open
    rth=slice(B0,B0+78)
    flat=(g.high[:,rth]==g.low[:,rth]); miss=np.isnan(c[:,rth])
    r=np.abs(np.diff(np.log(c[:,rth]),axis=1)); big=(r>0.02)
    v=np.nansum(g.volume[:,rth],1)
    df=pd.DataFrame(dict(y=y,days=1,flat=flat.sum(1)/78,miss=miss.sum(1),big=big.sum(1),vol=v,rth=np.abs(c[:,263]/o[:,B0]-1)*1e4))
    print(t, df.groupby("y").agg(dict(days="sum",flat="mean",miss="sum",big="sum",vol="median",rth="median")).round(3).to_string())
g=G("NQ"); 
last=pd.DataFrame(g.close).ffill(axis=1).iloc[:,-1].to_numpy(); first=pd.DataFrame(g.open).bfill(axis=1).iloc[:,0].to_numpy()
j=np.r_[np.nan,first[1:]/last[:-1]-1]*1e4
s=pd.Series(j,g.days); e=s[[d in ew for d in g.days]]
w=e.groupby([e.index.year,e.index.month]).apply(lambda x:" ".join(f"{d.day}:{v:.0f}" for d,v in x.items() if abs(v)>8))
print(w.to_string())
print("other days |jump| median",s.drop(e.index).abs().median())

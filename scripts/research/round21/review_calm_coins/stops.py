"""Fill every stop on hourly bars: the first hour whose high reaches the stop; pay the NEXT hour's open; the engine then adds fee and slippage. Then the chain on seven start days."""
import sys;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
from sim import *
import os
uni=sys.argv[1]; m=M(uni); name=lambda v:"/".join(map(str,v)); hr={}; ev={}
def hours(j):
    if j not in hr:
        f=f"data/cache/binance_vision/perp_1h/{m.cols[j]}.parquet"
        if os.path.exists(f):
            d=pd.read_parquet(f); d=d.set_index("time") if "time" in d.columns else d; hr[j]=d[["open","high"]].astype("float32").sort_index()
        else: hr[j]=None
    return hr[j]
def fill(t,j,sp,default):
    k=(t,j,round(sp,10))
    if k not in ev:
        d=hours(j); ev[k]=(default,default,sp)
        if d is not None:
            a=m.idx[t]; x=d.loc[a:a+pd.Timedelta("47h")]; h=np.flatnonzero(x.high.values[:24]>=sp*(1-1e-6))
            if len(h): z=h[0]; o=float(x.open.iloc[min(z+1,len(x)-1)]); ev[k]=(o,default,sp)
    return ev[k][0]
m.fill=fill; S=[v for v in GRID if v[3]]; V0=pd.read_parquet(R+f"V_{uni}.parquet"); A=[]
for o in range(7):
    V=pd.DataFrame({name(v):m.version(*v,off=o) for v in GRID}); c=chain(V); A.append(c); print(o,stats(c),flush=True)
a=pd.concat(A,axis=1).mean(axis=1); print("average of seven starts",stats(a)); a.rename("ret").to_csv(R+f"corrected_{uni}.csv",index_label="date")
print("chains alone, middle:",np.median([stats(c)["cagr"] for c in A]),np.median([stats(c)["sh"] for c in A]))
w=a[a.index.year!=2024]; print("without 2024",stats(w),"without best 10 days",stats(a.drop(a.nlargest(10).index)))
e=np.array(list(ev.values())); r=e[:,0]/e[:,2]-1; print("stops",len(e),"fill above stop, quantiles 5,50,95,99,max %",(np.quantile(r,[.05,.5,.95,.99,1])*100).round(1),"mean",(r.mean()*100).round(2),"lab-style mean",((e[:,1]/e[:,2]-1).mean()*100).round(2))

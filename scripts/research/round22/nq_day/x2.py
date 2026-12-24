"""Design look 2 (2017-2022 only): is the clock-hour check real, which days to trade, sizing by expected range."""
import csv, numpy as np, pandas as pd, json
from lib import G, ROOT
from nb import P, path, pnl, sh
W=csv.writer(open("/dev/null","w"))
ps={t:P(G(t,None,"2023-01-01")) for t in ("NQ","ES")}
base={}
for t,p in ps.items():
    a=np.mean([path(p,offset=o,exit="vwap") for o in range(6)],0); base[t]=(p,a)
vix=pd.read_parquet(ROOT/"scripts/research/round21/index_options/data/panel.parquet",columns=["VIX","VIX9D","VIX3M"])
vix.index=pd.DatetimeIndex(vix.index).tz_localize(None).normalize()
news=json.load(open(ROOT/"data/cache/lit_amd/news_dates.json"))
for t,(p,a) in base.items():
    g,c=pnl(p,a); r=(g-c)
    f=pd.DataFrame(index=p.days)
    v=vix.reindex(p.days,method="ffill").shift(1)
    f["vix"]=v.VIX; f["ts"]=v.VIX9D/v.VIX3M
    rng=pd.Series(np.nanmax(p.hi,1)/np.nanmin(p.lo,1)-1,p.days)
    f["rng5/20"]=(rng.rolling(5).mean()/rng.rolling(20).mean()).shift(1)
    f["rng14"]=rng.rolling(14).mean().shift(1)
    s14=pd.Series(p.sig[:,-1],p.days); f["absgap/sig"]=np.abs(p.gap)/s14.to_numpy()
    f["prevret"]=pd.Series(p.x[:,-1]/p.Cp-1,p.days).shift(1)/s14
    f["ret5"]=pd.Series(p.x[:,-1],p.days).pct_change(5).shift(1)
    fr=np.nanmax(p.hi[:,:6],1)/np.nanmin(p.lo[:,:6],1)-1
    f["first30/avg"]=fr/pd.Series(fr,p.days).rolling(14).mean().shift(1).to_numpy()
    print("==",t,"all",round(sh(r),2))
    for k in f:
        q=pd.qcut(f[k],5,labels=False,duplicates="drop")
        print(f"{k:12s}"," ".join(f"{r[q==i].mean()*1e4:6.1f}({sh(r[q==i]):4.1f})" for i in range(5)))
        W.writerow(["x2",f"{t} quintiles {k}","","",5])
    wd=[f"{r[r.index.weekday==i].mean()*1e4:.1f}" for i in range(5)]
    print("weekday bp",wd)
    for k,d in news.items():
        m=r.index.isin(pd.to_datetime(d)); print("news",k,m.sum(),f"{r[m].mean()*1e4:.1f} bp, other {r[~m].mean()*1e4:.1f}")
    W.writerow(["x2",f"{t} weekday and news","","",8])
    print("by year"," ".join(f"{y}:{sh(x):.1f}" for y,x in r.groupby(r.index.year)))

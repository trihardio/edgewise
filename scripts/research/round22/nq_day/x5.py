"""Design look 6 (2017-2022 only): the averaged band rule; sizing, days, and other trend readings."""
import csv, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, ROOT, B0
from nb import P, path, pnl, sh
W=csv.writer(open("trials.csv","a",newline=""))
ps={k:P(G(k,None,"2023-01-01")) for k in ("NQ","ES")}
vix=pd.read_parquet(ROOT/"scripts/research/round21/index_options/data/panel.parquet",columns=["VIX","VIX9D","VIX3M"]); vix.index=pd.DatetimeIndex(vix.index).tz_localize(None).normalize()
news=json.load(open(ROOT/"data/cache/lit_amd/news_dates.json"))
R={}
def show(n,k,g,c,w=1.0):
    r=(g-c)*w; r=pd.Series(r).fillna(0); x=r["2018":]; top=r.sort_values(ascending=False).iloc[10:].mean()*1e4
    print(f"{k} {n:36s} net {sh(r):5.2f} gross {sh((g*w).fillna(0)):5.2f} | {r.mean()*1e4:5.2f}bp, no best 10 days {top:5.2f} | "+" ".join(f"{sh(z):4.1f}" for _,z in r.groupby(r.index.year)))
    W.writerow(["x5",f"{k} {n}",round(sh(g*w),3),round(sh(r),3),1]); return r
for k,p in ps.items():
    ens=np.mean([path(p,offset=o,mult=m,exit=e) for o in range(6) for m in (.5,.75,1.,1.25) for e in ("vwap","both")],0)
    g,c=pnl(p,ens); R[k]=show("ensemble 48",k,g,c)
    ev=np.mean([path(p,offset=o,mult=m,exit="vwap") for o in range(6) for m in (.5,.75,1.,1.25)],0); gv,cv=pnl(p,ev); show("vwap exit 24",k,gv,cv)
    hr=np.mean([path(p,offset=o,mult=m,exit="vwap",step=12) for o in range(12) for m in (.5,.75,1.,1.25)],0); gh,ch=pnl(p,hr); show("vwap exit, hourly 48",k,gh,ch)
    s14=pd.Series(p.sig[:,-1],p.days); v=vix.reindex(p.days,method="ffill").shift(1).VIX/100/252**.5
    rng=pd.Series(np.nanmax(p.hi,1)/np.nanmin(p.lo,1)-1,p.days); rv=rng.ewm(halflife=5).mean().shift(1)
    for n,q in (("1/noise14",s14),("1/VIX",v),("1/range",rv)):
        w=(q.expanding(60).median()/q).clip(0,2).fillna(0); show("size "+n,k,gv,cv,w)
    w0=(v.expanding(60).median()/v).clip(0,2).fillna(0)
    prev=pd.Series(np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]],p.days)/s14
    show("skip after fall < -1.5 noise",k,gv,cv,(prev>-1.5)*1.0); show("skip after fall < -1",k,gv,cv,(prev>-1)*1.0)
    show("skip range below 0.6 of year median",k,gv,cv,(rv>0.6*rv.rolling(250,min_periods=60).median())*1.0)
    show("skip VIX<14",k,gv,cv,(v*100*252**.5>14)*1.0)
    show("skip FOMC days",k,gv,cv,~p.days.isin(pd.to_datetime(news["FOMC"]))*1.0)
    # other readings of the same trend: side of VWAP and open together, no band
    x=p.x; both=np.where((x>p.vw)&(x>p.O[:,None]),1,np.where((x<p.vw)&(x<p.O[:,None]),-1,0)).astype(float)
    def hold(sig,step,o):
        pos=np.zeros_like(sig); cur=np.zeros(len(sig))
        for j in range(5+o,77):
            if (j-5-o)%step==0: cur=sig[:,j]
            pos[:,j]=cur
        return pos
    a=np.mean([hold(both,12,o) for o in range(12)],0); show("side of VWAP and open, hourly",k,*pnl(p,a))
    onh,onl=np.nanmax(p.g.high[:,:B0],1),np.nanmin(p.g.low[:,:B0],1)
    s=np.where(x>onh[:,None],1,np.where(x<onl[:,None],-1,0)).astype(float); a=np.mean([hold(s,12,o) for o in range(12)],0); show("outside the overnight range, hourly",k,*pnl(p,a))
    ph=np.r_[np.nan,np.nanmax(p.hi,1)[:-1]]; pl=np.r_[np.nan,np.nanmin(p.lo,1)[:-1]]
    s=np.where(x>ph[:,None],1,np.where(x<pl[:,None],-1,0)).astype(float); a=np.mean([hold(s,12,o) for o in range(12)],0); show("outside yesterday's range, hourly",k,*pnl(p,a))

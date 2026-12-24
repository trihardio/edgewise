"""Design look 8 (2017-2022 only): overnight long after late selling (window, size, exit hour); fade day; last hour; ORB on calm days."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, B0
from nb import P, EW, path, pnl, sh
W=csv.writer(open("trials.csv","a",newline=""))
ps={k:P(G(k,None,"2023-01-01")) for k in ("NQ","ES")}
def show(n,r):
    r=pd.Series(np.asarray(r),days).fillna(0); n10=r.sort_values(ascending=False).iloc[10:].mean()*1e4; a=r[r!=0]
    print(f"{n:40s} net {sh(r):5.2f} {r.mean()*1e4:5.2f}bp all, {a.mean()*1e4:5.1f} active n{len(a):4d}, no best 10 {n10:5.2f} | "+" ".join(f"{sh(z):4.1f}" for _,z in r.groupby(r.index.year))); W.writerow(["x7",n,"",round(sh(r),3),1]); return r
for k,p in ps.items():
    g=p.g; days=p.days; s14=p.sig[:,-1]
    o=pd.DataFrame(g.open).bfill(axis=1).to_numpy(); last=pd.DataFrame(g.close).ffill(axis=1).iloc[:,-1].to_numpy()
    ew=np.array([d in EW for d in days]); brk=np.where(ew,np.r_[np.nan,o[1:,0]/last[:-1]],1.0)
    e16=np.r_[np.nan,p.fill[:-1,78]]*brk; e18=o[:,0]; sp=np.r_[np.nan,s14[:-1]]
    c2=2*g.cost/p.O
    lt={m:np.r_[np.nan,(p.x[:,-1]/p.x[:,77-m//5]-1)[:-1]] for m in (15,30,60,120,240)}
    for m in lt: show(f"{k} on: last {m}m < 0",np.where(lt[m]<0,p.O/e16-1-c2,0))
    w=np.mean([np.clip(-lt[m]/(sp*np.sqrt(m/390)),0,1) for m in (15,30,60,120)],0)
    show(f"{k} on: sized by selling, 4 windows",w*(p.O/e16-1-c2))
    w2=np.mean([(lt[m]<0) for m in (15,30,60,120)],0); r=show(f"{k} on: votes of 4 windows",w2*(p.O/e16-1-c2))
    show(f"{k}    same, from 18:00",w2*(p.O/e18-1-c2))
    for b,h in ((114,"03:30"),(150,"06:30"),(174,"08:30")): show(f"{k}    same, out at {h}",w2*(o[:,b]/e16-1-c2))
    z=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/s14
    for a,b in ((-9,-1.5),(-1.5,0),(0,9)): show(f"{k}    votes, day before z {a}..{b}",np.where((z>=a)&(z<b),w2,0)*(p.O/e16-1-c2))
    ev=np.mean([path(p,offset=q,mult=m,exit="vwap") for q in range(6) for m in (.5,.75,1.,1.25)],0)
    gv,cv=pnl(p,ev)
    for th in (-1,-1.5,-2): show(f"{k} fade the band rule after z<{th}",(-gv-cv)*(z<th))
    show(f"{k} fade after z<-1.5 and gap down",(-gv-cv)*((z<-1.5)&(p.gap<0)))
    rl=np.where(z<-1.5,p.fill[:,78]/p.fill[:,1]-1-c2,0); show(f"{k} long all day after z<-1.5",rl)

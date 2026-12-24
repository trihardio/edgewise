"""Design look 7 (2017-2022 only): the day after a big fall, taken apart; fade or long instead; twins with random days dropped."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G
from nb import P, path, pnl, sh
W=csv.writer(open("trials.csv","a",newline=""))
ps={k:P(G(k,None,"2023-01-01")) for k in ("NQ","ES")}
rg=np.random.default_rng(1)
def f(r): r=pd.Series(r).dropna(); return f"{r.mean()*1e4:6.1f}bp t{r.mean()/r.std()*len(r)**.5:5.1f} n{len(r):4d}"
for k,p in ps.items():
    s14=p.sig[:,-1]; day=(p.x[:,-1]/p.Cp-1); z=np.r_[np.nan,day[:-1]]/s14
    oc=np.r_[np.nan,(p.x[:,-1]/p.O-1)[:-1]]/s14; z2=np.r_[np.nan,np.nan,day[:-2]]/s14
    L=np.mean([path(p,offset=o,mult=m,exit="vwap",side=1) for o in range(6) for m in (.5,.75,1.,1.25)],0)
    S=np.mean([path(p,offset=o,mult=m,exit="vwap",side=-1) for o in range(6) for m in (.5,.75,1.,1.25)],0)
    rL=np.subtract(*pnl(p,L)); rS=np.subtract(*pnl(p,S)); r=rL+rS
    print("==",k,"by yesterday's move in noise units: both | long | short | gap up today | gap down today")
    for a,b in ((-9,-2),(-2,-1.5),(-1.5,-1),(-1,-.5),(-.5,0),(0,.5),(.5,1),(1,1.5),(1.5,9)):
        m=(z>=a)&(z<b); print(f"{a:5}..{b:<4}",f(r[m]),"|",f(rL[m])[:14],"|",f(rS[m])[:14],"|",f(r[m&(p.gap>0)]),"|",f(r[m&(p.gap<0)]))
    W.writerow(["x6",f"{k} after-fall anatomy","","",45])
    print("open-to-close fall yesterday <-1:",f(r[oc<-1]),"else",f(r[oc>=-1])); print("two days ago < -1:",f(r[(z2<-1)]))
    base=sh(r); keep=z>-1; got=sh(r[keep].reindex(p.days).fillna(0)); n=(~keep).sum()
    tw=[sh(r.where(~np.isin(np.arange(len(r)),rg.choice(len(r),n,False)),0)) for _ in range(2000)]
    # twins that drop the same number of days from the same volatility fifth
    q=pd.qcut(pd.Series(s14).rank(method="first"),5,labels=False).to_numpy(); tv=[]
    for _ in range(2000):
        d=np.concatenate([rg.choice(np.flatnonzero(q==i),((~keep)&(q==i)).sum(),False) for i in range(5)]); x=r.to_numpy().copy(); x[d]=0; tv.append(x.mean()/x.std()*252**.5)
    print(f"skip z<-1: {base:.2f} -> {got:.2f}, dropped {n}; random twins 95% {np.quantile(tw,.95):.2f}, share above {np.mean(np.array(tw)>=got):.4f}; same volatility {np.quantile(tv,.95):.2f}, {np.mean(np.array(tv)>=got):.4f}")

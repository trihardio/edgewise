"""Design look 9 (2017-2022 only): take profit far out, late entries, the NQ/ES ratio, correlations of the pieces."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, B0
from nb import P, path, pnl, sh
W=csv.writer(open("trials.csv","a",newline=""))
ps={k:P(G(k,None,"2023-01-01")) for k in ("NQ","ES")}
def show(n,r):
    r=r.fillna(0); print(f"{n:44s} net {sh(r):5.2f} {r.mean()*1e4:5.2f}bp | "+" ".join(f"{sh(z):4.1f}" for _,z in r.groupby(r.index.year))); W.writerow(["x8",n,"",round(sh(r),3),1]); return r
M=(.5,.75,1.,1.25)
def E(p,**k): return np.mean([path(p,offset=o,mult=m,exit="vwap",**k) for o in range(6) for m in M],0)
def cap(p,pos,k):
    z=(p.x/p.O[:,None]-1)/p.sig; out=pos.copy(); hit=np.cumsum((z>k),1)>0; dn=np.cumsum((z<-k),1)>0
    out[(out>0)&hit]=0; out[(out<0)&dn]=0; return out
R={}
for k,p in ps.items():
    a=E(p); z=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/p.sig[:,-1]; ok=~(z<-1)
    R[k+" band"]=show(k+" band, calm yesterday",np.subtract(*pnl(p,a))*ok)
    for t in (1.5,2,2.5,3): show(f"{k}   out for the day at {t} noise",np.subtract(*pnl(p,cap(p,a,t)))*ok)
    show(k+"   entries to 15:30",np.subtract(*pnl(p,E(p,last_entry=360)))*ok)
    show(k+"   first check 60",np.subtract(*pnl(p,E(p,first=60)))*ok)
    show(k+"   noise of 30 days",np.subtract(*pnl(p,E(p,sig=p.noise(30))))*ok)
    show(k+"   noise of 60 days",np.subtract(*pnl(p,E(p,sig=p.noise(60))))*ok)
    show(k+"   noise of 5 days",np.subtract(*pnl(p,E(p,sig=p.noise(5))))*ok)
# ratio NQ/ES: same band rule on the ratio, long one and short the other at equal money
a,b=ps["NQ"],ps["ES"]
x=(a.x/a.O[:,None])/(b.x/b.O[:,None]); mv=np.abs(x-1); s=pd.DataFrame(mv).rolling(14,min_periods=10).mean().shift(1).to_numpy()
fr=(a.fill/a.O[:,None])-(b.fill/b.O[:,None]); d=np.diff(fr,axis=1); cst=(a.g.cost/a.O+b.g.cost/b.O)
for m in (.5,1,1.5):
    out=[]
    for o in range(12):
        pos=np.zeros(x.shape); cur=np.zeros(len(x))
        for j in range(5+o,77):
            if (j-5-o)%12==0:
                sg=np.where(x[:,j]>1+m*s[:,j],1,np.where(x[:,j]<1-m*s[:,j],-1,0)); cur=np.where(np.isnan(s[:,j]),0,np.where(sg!=0,sg,np.where(cur*(x[:,j]-1)<0,0,cur)))
            pos[:,j]=cur
        out.append(pos)
    q=np.mean(out,0); g=np.nansum(q[:,:-1]*d[:,1:],1); t=np.abs(np.diff(np.c_[np.zeros(len(q)),q],axis=1)).sum(1)
    print("ratio gross",round(sh(pd.Series(g)),2)); show(f"NQ over ES, band {m}",pd.Series(g-t*cst,a.days))

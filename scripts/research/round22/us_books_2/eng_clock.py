"""Leveraged Engine A sized by the fund-flow clock. Every version of the clock as a size factor on the engine's own weights (whole book or its stock funds only); each January the best tenth by past
Sharpe, averaged. Luck: the flow series slid against the market, search included. eng_clock.py [slides]"""
import sys, itertools
from pathlib import Path
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
ME=Path(__file__).resolve().parent; D=ME/"data"; z=np.load(D/"eng.npz"); d=z["d"]; yr=d.astype("datetime64[Y]").astype(int)+1970; W,ON,ID,cash,FL=(z[k].astype("f8") for k in("W","ON","ID","cash","fl")); cols=[str(c) for c in z["cols"]]; EQ=np.array([c in("TQQQ","SOXL","UPRO") for c in cols]); T=len(d); K=int(sys.argv[1]) if len(sys.argv)>1 else 0
def runo(W,fee=5e-4):
    n=np.vstack([0*W[:1],W[:-1]]); o=np.vstack([0*W[:2],W[:-2]]); g1=(o*ON).sum(1)+(1-o.sum(1))*cash; dr=(o*(1+ON))/(1+g1)[:,None]; t=np.abs(n-dr).sum(1); return (1+g1)*(1-fee*t)*(1+(n*ID).sum(1))-1,t
def zs(x,n,win=500,mn=120): s=pd.Series(x).rolling(n,min_periods=n//2).sum(); return ((s-s.rolling(win,min_periods=mn).mean())/s.rolling(win,min_periods=mn).std()).values
SZ=[(1.25,1,.75),(1.4,1,.6),(1.5,1,.5),(1.3,1,.3),(1,1,.5),(1,1,0),(1.5,1,1),(1.5,1,0)]; VER=list(itertools.product(range(3),(5,10,20,40),(.25,.5,1),SZ,(1,5),(0,1)))
def apply(m,eq,fee=5e-4,W=W): V=W*(np.where(EQ,m[:,None],1.) if eq else m[:,None]); V=V/np.maximum(V.sum(1),1)[:,None]; return runo(V,fee)
def paths(FL,fee=5e-4):
    o=np.zeros((len(VER),T)); Z={(g,n):zs(FL[:,g],n) for g in range(3) for n in(5,10,20,40)}
    for q,(g,n,k,s,sm,eq) in enumerate(VER):
        x=Z[g,n]; m=np.where(x<-k,s[0],np.where(x>k,s[2],s[1])).astype("f8"); m=np.where(np.isfinite(x),m,1.); m=pd.Series(m).rolling(sm,min_periods=1).mean().values if sm>1 else m; o[q]=apply(m,eq,fee)[0]
    return o
m0=yr>=2011
def st(r,m=m0):
    x=r[m]; e=np.cumprod(1+x); n=len(x)/252; ex=x-cash[m]; return dict(cagr=100*(e[-1]**(1/n)-1),sh=x.mean()/x.std()*252**.5,sx=ex.mean()/ex.std()*252**.5,dd=100*(1-e/np.maximum.accumulate(np.r_[1,e])[1:]).max(),vol=x.std()*1587.45)
def same(r,b,m=m0):
    """excess returns scaled to the base's swings: points a year, t, years better, return at equal swings"""
    k=(b-cash)[m].std()/(r-cash)[m].std(); q=(r-cash)[m]*k-(b-cash)[m]; y=pd.Series(q).groupby(yr[m]).sum(); rr=np.where(m,(r-cash)*k+cash,0); return k,q.mean()*25200,q.mean()/q.std()*len(q)**.5,int((y>0).sum()),len(y),st(rr)["cagr"]
def roll(M,b,share=.1,first=2011,y0=2008):
    o=np.zeros(T); C={}
    for Y in range(first,2027): m=(yr>=y0)&(yr<Y); s=(M[:,m]-cash[m]).mean(1)/M[:,m].std(1); C[Y]=np.argsort(-s)[:max(1,int(len(M)*share))]; o[yr==Y]=M[C[Y]][:,yr==Y].mean(0)
    return o,C
def ln(n,r,b): s=st(r); k=same(r,b); print(f"{n:44s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} xs {s['sx']:.2f} DD {s['dd']:.0f} vol {s['vol']:.0f} | equal swings {k[5]:.1f}% ({k[1]:+.1f}, t {k[2]:+.1f}, {k[3]}/{k[4]})",flush=True); return s,k
if __name__=="__main__":
    b,t=runo(W); ln("engine A as it is",b,b); M=paths(FL); sh=(M[:,m0]-cash[m0]).mean(1)/M[:,m0].std(1)*252**.5; s0=st(b)["sx"]; print("versions",len(M),"better Sharpe than plain",(sh>s0).mean().round(2),"mean",sh.mean().round(2),"plain",round(s0,2)); print("  by group",{g:sh[[q for q,v in enumerate(VER) if v[0]==i]].mean().round(3) for i,g in enumerate(("index","ndx","spx"))},"span",{n:sh[[q for q,v in enumerate(VER) if v[1]==n]].mean().round(3) for n in(5,10,20,40)},"scope",{e:sh[[q for q,v in enumerate(VER) if v[5]==e]].mean().round(3) for e in(0,1)},"size",{str(s):sh[[q for q,v in enumerate(VER) if v[3]==s]].mean().round(3) for s in SZ}); rows=[]
    ln("mean of all versions",M.mean(0),b); R={}
    for sh_ in(.02,.05,.1,.25): r,C=roll(M,b,sh_); s,k=ln(f"rolling, best {100*sh_:.0f}%",r,b); R[sh_]=r; rows.append(["engine x clock",f"best {sh_}",s["cagr"],s["sh"],f"equal swings {k[1]:.1f} t {k[2]:.1f}"])
    for eq in(0,1): q=[i for i,v in enumerate(VER) if v[5]==eq]; ln("rolling best 10%, "+("stock funds only" if eq else "whole book"),roll(M[q],b)[0],b)
    y=lambda r:{int(u):round(100*(np.prod(1+r[yr==u])-1)) for u in range(2011,2027)}; print("plain  ",y(b)); print("clocked",y(R[.1])); np.savez(D/"eng_clock.npz",r=R[.1],b=b)
    lag=[ln(f"clock {l} day(s) later",roll(paths(np.vstack([np.full((l,3),np.nan),FL[:-l]])),b)[0],b) for l in(1,3)]
    if K:
        rng=np.random.default_rng(3); a=int(np.flatnonzero(np.isfinite(FL[:,0]))[0]); o=[]
        for _ in range(K):
            s=int(rng.integers(260,T-a-260)); F=FL.copy(); F[a:]=np.roll(FL[a:],s,axis=0); r=roll(paths(F),b)[0]; o.append((same(r,b)[1],st(r)["sx"]))
        o=np.array(o); k=same(R[.1],b); print(f"{K} slides: equal-swing gain mean {o[:,0].mean():+.1f}, 95% {np.quantile(o[:,0],.95):+.1f}, best {o[:,0].max():+.1f}; real {k[1]:+.1f}, beaten by {100*(o[:,0]>=k[1]).mean():.0f}%")
    import csv; w=csv.writer(open(ME/"trials.csv","a",newline="",encoding="utf-8")); w.writerows(rows); w.writerow(["engine x clock","1152 versions","","",""])

"""Kept Reports: the desk's Report Day picks are not sold at the closing auction but kept overnight on margin, a share of each pick leaving after H more sessions, with SPY sold against them (through SDS, half the cash).
Weights are the ones the growing desk really traded. Everything is a share of the desk's equity, net of bills on the money used, borrowing spread on what free cash does not cover, fund fee, hedge trades.
keep(ev, Hs, ...) -> dict(ret, L, h, n)"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
O=Path(__file__).resolve().parent; sys.path.insert(0,str(O.parent/"review_us_desk"))
from r6 import *
PF=O.parent/"portfolio/data"; US=pd.read_parquet(PF/"us.parquet"); USE=pd.read_parquet(PF/"us_use.parquet"); DI=pd.DatetimeIndex(days.astype("datetime64[ns]")); USE=USE.reindex(DI).fillna(0); eq=(1+US.desk_new_1.reindex(DI).fillna(0)).cumprod().values; EQ0=np.r_[1,eq[:-1]]
WE,WD=.215,.785                                                    # Engine A and the desk as shares of the US money (accounts.json: 8 and 29 of 37)
FREE=(USE.cash-USE.hedge/2).clip(lower=0).values; LAST_T=int(np.searchsorted(days,np.datetime64("2026-12-21")))+1
r_=np.nan_to_num(RR).astype("f8"); fd,rd,se=pack()
def traded(e,cap,ref):
    """share of equity the growing desk really put into each pick"""
    e=e[(e.w>0)&(e.e0<LAST_T)].copy(); w=np.minimum(e.w.values,cap*np.nan_to_num(e.dv20.values)/(1e5*EQ0[e.e0.values])); s=pd.Series(w).groupby(e.e0.values).transform("sum").values; lim=USE[ref].values[e.e0.values]; e["v"]=w*np.where(s>0,np.minimum(1,np.where(lim>0,lim,s)/np.maximum(s,1e-12)),0); return e
RDk=traded(rd,.001,"report"); RDk=RDk[RDk.e0>=S0]; RDk["v"]=RDk.v/RDk.eo; RDk["t"]=RDk.e0       # value at the close
SEk=traded(se,.003,"bought"); SEk["t"]=SEk.e0+1; SEk=SEk[SEk.t<LAST_T-1]; SEk["v"]=SEk.v*(1+r_[SEk.t.values,SEk.c.values])
def keep(e,Hs=(1,2,3,5,10,21),hr=1.,cost=1.,size=1.,extra=0.,idx=None,wts=None,spread=.015,parts=False):
    """extra: added cost a sale. Shares: 1/len(Hs) of each pick leaves at each horizon."""
    idx=spy if idx is None else idx; L=np.zeros(T+1); P=np.zeros(T+1); S=np.zeros(T+1); m=max(Hs); k=np.arange(1,m+1); w=np.ones(len(Hs))/len(Hs) if wts is None else np.array(wts); left=np.array([w[[h>=j for h in Hs]].sum() for j in k]); t=e.t.values; c=e.c.values; g=e.v.values*size
    for j in k:                                                    # night j: held from close t+j-1 to close t+j
        a=t+j; ok=a<LAST_T; x=np.zeros(len(e)); x[ok]=r_[a[ok],c[ok]]; np.add.at(L,a[ok],(g*left[j-1])[ok]); np.add.at(P,a[ok],(g*left[j-1]*x)[ok]); g=g*(1+x); s=left[j-1]-(left[j] if j<m else 0); np.add.at(S,a[ok],(g*s)[ok])
    L,P,S=L[:T],P[:T],S[:T]; h=hr*L; fr=np.r_[0,FREE[:-1]]; bor=np.maximum(0,L+h/2-fr); d=np.diff(np.r_[h,0]); nt=np.r_[0,np.diff(days).astype(int)]
    ret=P-L*TB-h*(idx-TB)-h*.0045*cost*nt/365-bor*spread*cost*nt/365-np.abs(d)*.00025*cost-S*(extra+.00125*(cost-1))
    return dict(ret=ret,L=L,h=h,bor=bor,sold=S)
def s3(n,x,y0=2016,q=None):
    m=(yr>=y0)&(np.arange(T)<LAST_T); z=x[m]; z2=x[(yr>=2022)&m]; c=np.cumsum(z); print(f"{n:44s} {252e2*z.mean():5.1f} /22 {252e2*z2.mean():5.1f} sr {z.mean()/z.std()*252**.5:5.2f} /22 {z2.mean()/z2.std()*252**.5:5.2f} t {z.mean()/z.std()*len(z)**.5:4.1f} fall {100*(np.maximum.accumulate(np.r_[0,c])[1:]-c).max():4.1f} wd {100*z.min():5.1f} |",*[round(100*x[(yr==Y)&m].sum(),1) for Y in range(2016,2027)],"" if q is None else f"| L {q['L'][m].mean():.2f}/{q['L'][m].max():.2f} bor {q['bor'][m].mean():.2f}",flush=True)
if __name__=="__main__":
    print("check: my shares against the desk's own record", np.abs(pd.Series(traded(rd,.001,"report").groupby("e0").v.sum()).reindex(range(T)).fillna(0).values-USE.report.values)[yr>=2016].max().round(4)); q=pd.read_parquet(H.parents[1]/"round21/etf_flows/data/nav.parquet"); print("funds with own value:",sorted(set(q.s))[:0],[x for x in ("SDS","SH","TWM","RWM","SPXU","QID") if (q.s==x).any()])
    for hr,nm in ((0,"no hedge"),(1,"SPY")):
        for Hs in ((1,),(2,),(3,),(5,),(10,),(21,),(42,),(1,2,3,5,10,21),(3,5,10,21),(5,10,21,42)): q=keep(RDk,Hs,hr); s3(f"RD {nm} {Hs}",q["ret"],q=q)
    for Hs in ((3,),(10,),(21,),(3,5,10,21)): q=keep(RDk,Hs,1,idx=iwm); s3(f"RD IWM {Hs}",q["ret"],q=q)
    q=keep(RDk,(3,5,10,21),1,idx=(iwm+spy)/2); s3("RD half SPY half IWM (3,5,10,21)",q["ret"],q=q)
    for c in (1.,2.): q=keep(RDk,(3,5,10,21),1,c); s3(f"RD SPY 3-21 cost x{c}",q["ret"],q=q)
    q=keep(RDk,(3,5,10,21),1,extra=.002); s3("RD SPY 3-21, 20 bps more a sale",q["ret"],q=q)
    for Hs in ((1,),(3,),(5,),(10,),(3,5,10,21)): q=keep(SEk,Hs); s3(f"Session kept {Hs}",q["ret"],q=q)
    for nm,f in (("mc<2bn",RDk.mc<2e9),("2-10bn",(RDk.mc>=2e9)&(RDk.mc<1e10)),(">10bn",RDk.mc>=1e10),("up on day",1/RDk.eo-1>0),("down on day",1/RDk.eo-1<=0)): q=keep(RDk[f],(3,5,10,21)); s3("RD 3-21 "+nm,q["ret"],q=q)

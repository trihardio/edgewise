"""The US Desk with every lot `lev` times as large, in the reviewer's own simulator (s_us.py's patches: closing auction, TWM), growing from $100,000 in 2016. Cash may go below zero: borrowed money pays bills + 1.5%.
mlim: margin the desk may use, a share of its own equity: (1 - Engine A's 0.9 x 0.215) / 0.785. Order limits (0.1% and 0.3% of the stock's daily money) do not move. -> data/desk15.npz"""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
O=Path(__file__).resolve().parent; PF=O.parent/"portfolio"; RD=O.parent/"review_us_desk"; sys.path.insert(0,str(RD))
import desk; import pandas as pd; src=(RD/"desk.py").read_text(encoding="utf-8"); st_=(PF/"s_us.py").read_text(encoding="utf-8")
def sub(a,b,n=1):
    global src
    assert src.count(a)==n,(a,src.count(a)); src=src.replace(a,b)
exec("\n".join(l for l in st_.splitlines() if l.startswith("sub(")))
sub("twm=None,rec=None):","twm=None,rec=None,lev=1.,mlim=1.,sp=.015,only=None):")
sub("w=eq/(54*Vn[x]); ","w=lev*eq/(54*Vn[x]); "); sub("if w>min(cash,room): w=min(cash,room)","if w>min(cash+BL*eq,room): w=min(cash+BL*eq,room)"); sub("if w<.2*eq/(54*Vn[x])","if w<.2*lev*eq/(54*Vn[x])")
sub("cash=1.; V=np.zeros(0)","BL=0. if lev==1 else 9.; cash=1.; V=np.zeros(0)"); sub("cash*=1+TB[t];","cash*=1+TB[t]; cash+=min(0.,cash-sh/2)*sp*cost*int((days[t]-days[t-1]).astype(int))/365 if lev>1 else 0.;")
sub("room=eq-(V.sum()+","room=mlim*eq-(V.sum()+"); sub("room=e2-V.sum()*mg[0]","room=mlim*e2-V.sum()*mg[0]")
sub("w=np.minimum(rw[k]*eq,","w=np.minimum(lev*rw[k]*eq,"); sub("w=np.minimum(xw[k]*e2,","w=np.minimum(lev*xw[k]*e2,"); sub("lim=max(0.,min(cash,room)); w=w*min(1,lim/max","lim=max(0.,min(cash+BL*e2,room)); w=w*min(1,lim/max")
exec(compile(src,"desk15","exec"),desk.__dict__)
from r6 import *
s16=int(np.searchsorted(days,np.datetime64("2016-01-01"))); n=pd.read_parquet(O.parents[1]/"round21/etf_flows/data/nav.parquet"); n=n[n.s=="TWM"].copy(); n["d"]=n.d.values.astype("datetime64[D]"); v=n.drop_duplicates("d").set_index("d").nav.reindex(days).ffill().values
tw=np.nan_to_num(np.r_[0,v[1:]/v[:-1]-1]); tw=np.where(np.abs(tw+2*iwm)>.04,-2*iwm,tw); fd,rd,se=pack(); ML=(1-.9*.215)/.785
def go(lev,cost=1.,small=.5,which="desk",mlim=None,size=1e5):
    rec={q:np.zeros(T) for q in ("lots","hedge","report","session","cash","bought","orders")}; a=(fd,rd,se) if which=="desk" else (fd,)
    r=desk.run(*a,hedge=HL,grow=True,s0=s16,cost=cost,auc=True,twm=tw,mg=(small,.3,.5) if small!=1. or lev>1 else (1.,.5,.5),rec=rec,lev=lev,mlim=ML if mlim is None else mlim,size=size); return r,rec
if __name__=="__main__":
    U=pd.read_parquet(PF/"data/us.parquet"); m=(yr>=2016)&(days<=np.datetime64("2026-12-21")); out={}
    r,rec=go(1.,1.,1.,mlim=1.); print("same as the portfolio lab's desk at 1x:",np.abs(r[m]-U.desk_new_1.values).max())
    for w in ("desk","fd"):
        for small in (.5,1.):
            for lev in (1.,1.25,1.5,2.,2.5):
                for c in (1.,2.):
                    r,rec=go(lev,c,small,w); k=f"{w}_{small}_{lev}_{int(c)}"; out["r_"+k]=r; u=rec
                    if c==1:
                        for q in rec: out[f"{q}_{k}"]=rec[q]
                    st(f"{w} lev {lev} small {small} x{int(c)} lots {rec['lots'][m].mean():.2f}/{rec['lots'][m].max():.2f} cash<0 {100*(rec['cash'][m]-rec['hedge'][m]/2<0).mean():.0f}%",r)
    np.savez(O/"data/desk15.npz",days=days,**out)

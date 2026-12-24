"""The book in whole micro contracts: MNQ $2 a point, MES $5 a point, targets rounded at every check, one tick and $0.62 a contract a side.
Weights: chain() of system.py, from earlier years only. Also the fresh sessions of 14-22 December 2026 and a truncation proof."""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D, B0, stats, by_year, expiry_weeks
from nb import P, path, sh
from system import M, OFF, WIN, chain, pieces
MULT={"NQ":2.0,"ES":5.0}
USE=[f"{m}.{k}" for m in MULT for k in ("band","fade","night","orb")]

def parts(p):
    days=p.days; noise=p.sig[:,-1]; z=np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/noise
    band=np.mean([path(p,offset=o,mult=m,exit="vwap",last_entry=360) for o in OFF for m in M],0)
    w=np.where(z>-1,1.,np.where(z>-1.5,.5,0.))*~np.isnan(z); f=((z<-1.5)&(p.gap<0))*1.
    v=np.mean([np.r_[False,(p.x[:,-1]<p.x[:,77-m//5])[:-1]] for m in WIN],0)*p.g.after_full
    s=np.sign(p.x[:,0]-p.O); h,l=p.hi[:,0],p.lo[:,0]; take=((np.abs(p.x[:,0]-p.O)/(h-l)>=.25)&(s!=0))*s
    e,stop,ex,done=p.fill[:,1],np.where(s>0,l,h),p.fill[:,78].copy(),np.zeros(len(s),bool)
    for j in range(1,78):
        hit=~done&(((s>0)&(p.lo[:,j]<=stop))|((s<0)&(p.hi[:,j]>=stop)))
        ex=np.where(hit,np.where(s>0,np.minimum(stop,p.fill[:,j]),np.maximum(stop,p.fill[:,j])),ex); done|=hit
    return dict(band=band*w[:,None],fade=-band*f[:,None],night=v,orb=take,orb_pts=np.nan_to_num(ex-e))

def simulate(ps,ws,E0,lev,whole=True,first="2020-01-01"):
    days=ps["NQ"].days; pt={k:parts(p) for k,p in ps.items()}; eq=E0; out=[]; n=[]
    rd=np.round if whole else (lambda a:a)
    for i in np.flatnonzero(days>=first):
        pnl=0.; k=ws[min(days[i].year,2026)]; base=eq
        for m,p in ps.items():
            q=pt[m]; mu=MULT[m]; c=p.g.cost*mu; O=p.O[i]; unit=base*lev/(O*mu)
            t=rd(unit*(k[f"{m}.band"]*q["band"][i]+k[f"{m}.fade"]*q["fade"][i])); d=np.diff(p.fill[i])
            pnl+=(t[:-1]*d[1:]).sum()*mu-np.abs(np.diff(np.r_[0,t])).sum()*c
            u=rd(unit*k[f"{m}.orb"]*q["orb"][i]); pnl+=u*q["orb_pts"][i]*mu-2*abs(u)*c
            v=rd(unit*k[f"{m}.night"]*q["night"][i]); e16=p.fill[i-1,78]*p.roll[i]; pnl+=(v*(O-e16)*mu-2*v*c) if v else 0.
            n.append(abs(t).max()+abs(u)+v)
        eq+=pnl; out.append(pnl/base)
    return pd.Series(out,days[days>=first])

def proof(tag="NQ",k=60):
    """Rebuild positions with everything after the check bar thrown away: they must not change."""
    g=G(tag,"2024-01-01","2026-12-12"); p=P(g); a=np.mean([path(p,offset=o,mult=m,exit="vwap",last_entry=360) for o in OFF for m in M],0); rg=np.random.default_rng(5); bad=0
    for _ in range(k):
        i=rg.choice([x for x in range(30,len(g.days)) if g.days[x] not in expiry_weeks()]); j=int(rg.integers(6,76)); h=G(tag,"2024-01-01","2026-12-12")
        for c in ("open","high","low","close","volume","pv"):
            x=getattr(h,c)[:i+1].copy(); x[i,B0+j+1:]=x[i,B0+j]*(1+rg.normal(0,.05)); setattr(h,c,x)
        h.days=h.days[:i+1]; q=P(h); b=np.mean([path(q,offset=o,mult=m,exit="vwap",last_entry=360) for o in OFF for m in M],0); bad+=not np.isclose(a[i,:j+1],b[i,:j+1]).all()
    print(f"truncation proof: {k-bad} of {k} positions identical")

if __name__=="__main__":
    R,_=pd.read_pickle(D/"streams.pkl"); r,ws=chain(R[:"2026-12-11"],use=USE)
    ps={k:P(G(k,None,"2026-12-12")) for k in MULT}
    proof()
    a=simulate(ps,ws,1e5,1,False); print("fractions, one net order book",stats(a),"corr with chain",round(np.corrcoef(a,r.reindex(a.index))[0,1],4))
    for E,l in ((1e5,1),(1e5,2),(1e5,3),(1e6,1),(25e3,2)):
        x=simulate(ps,ws,E,l); print(f"whole contracts ${E:,.0f} at {l}x",stats(x),"|",by_year(x))

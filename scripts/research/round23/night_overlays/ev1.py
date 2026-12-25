"""Do the desk's day trades keep paying after the close? Drift of Report Day and Session Reports picks from the close of the day they are sold, less SPY / IWM."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
H0=Path(__file__).resolve().parent; sys.path.insert(0,str(H0.parent/"review_us_desk"))
from r6 import *
fd,rd,se=pack(); r=np.nan_to_num(RR); cs=np.cumsum(np.log1p(r),0); m1=np.cumsum(np.log1p(spy)); m2=np.cumsum(np.log1p(iwm))
def tab(n,e,off=0):
    e=e[(e.w>0)&(days[e.e0.values]>=np.datetime64("2016-01-01"))]; t=e.e0.values+off; c=e.c.values; w=e.w.values; y=yr[e.e0.values]; print(n,"events",len(e),"mean w",w.mean().round(4))
    for Hd in (1,2,3,5,10,21,42):
        ok=t+Hd<T; b=t+Hd; x=np.where(ok,np.exp(cs[np.minimum(b,T-1),c]-cs[t,c])-1,np.nan); s=np.exp(m1[np.minimum(b,T-1)]-m1[t])-1; i=np.exp(m2[np.minimum(b,T-1)]-m2[t])-1; a=x-s; k=ok&(w>0)
        dd=pd.DataFrame(dict(d=t,a=a*w,w=w,y=y))[k].groupby("d").sum(); g=pd.DataFrame(dict(a=a*w,w=w,y=y))[k].groupby("y").sum(); z=dd.a; print(f"  H{Hd:3d} vs SPY wmean {1e4*(a*w)[k].sum()/w[k].sum():6.1f} bps  vs IWM {1e4*((x-i)*w)[k].sum()/w[k].sum():6.1f}  t(days) {z.mean()/z.std()*len(z)**.5:.1f} med {1e4*np.nanmedian(a[k]):.0f} |",*[round(v) for v in 1e4*g.a/g.w])
tab("Report Day",rd); tab("  strong (w top half)",rd[rd.w>rd.w[rd.w>0].median()]); tab("  small <2bn",rd[rd.mc<2e9]); tab("  2bn+",rd[rd.mc>=2e9]); tab("Session Reports from close of report day",se); tab("Session Reports from next close",se,1)
o=1/rd.eo-1; print("Report Day open to close, weighted bps",round(1e4*(o*rd.w).sum()/rd.w.sum(),1)); print("spread hsc bps med",1e4*rd.hsc[rd.w>0].median(), "sum of w a day, mean",rd.groupby("e0").w.sum().mean())

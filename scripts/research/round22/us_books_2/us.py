"""Shared tables and simulator of lab us_books_2: repaired US prices (repair.py), bills, index funds, event books (book.c), January choice, hedge, comparisons."""
import ctypes, numpy as np, pandas as pd, warnings; warnings.simplefilter("ignore"); np.seterr(all="ignore")
from pathlib import Path
ME=Path(__file__).resolve().parent; D=ME/"data"; RR=ME.parents[1]; O19=RR/"round19/us_factory/data"
z=np.load(O19/"meta.npz",allow_pickle=True); days,ciks,LAST,SRC,END,YS=(z[k] for k in ("days","ciks","LAST","SRC","END","YS")); T,N=len(days),len(ciks); yr=days.astype("datetime64[Y]").astype(int)+1970; mon=days.astype("datetime64[M]")
b=pd.read_csv(RR.parents[1]/"data/cache/learn/fundamentals/fred-DTB3.csv"); b=pd.Series(pd.to_numeric(b.iloc[:,1],errors="coerce").values,pd.to_datetime(b.iloc[:,0])).dropna(); BILL=b.reindex(pd.to_datetime(days),method="ffill").values/100; TB=np.r_[0,BILL[:-1]*np.diff(days).astype(int)/365]
_e=np.load(RR/"round21/review_filing_drift_2/data/ev.npz"); IWM,SPY=_e["iwm"].astype("f8"),_e["spy"].astype("f8"); LI=np.r_[0,np.cumsum(np.log1p(IWM))]
RX=np.load(D/"RX.npy",mmap_mode="r"); arr=lambda k: np.load(O19/f"{k}.npy",mmap_mode="r")
_so=ctypes.CDLL(str(D/"book.so")); P_=lambda a: a.ctypes.data_as(ctypes.c_void_p)
def sess(d): return int(np.searchsorted(days,np.datetime64(d)))
class Book:
    """events on a compact return matrix. i fill day, eo open/close on that day or nan (fill at the close), hc cost a side"""
    def __init__(s,j,i,eo,hc,score): s.J,s.c=np.unique(j,return_inverse=True); s.R=np.zeros((T,len(s.J)),"f4"); [s._load(q) for q in range(0,len(s.J),500)]; s.j,s.i,s.eo,s.hc,s.g=j,i.astype("i8"),eo.astype("f8"),hc.astype("f8"),score.astype("f8")
    def _load(s,q): s.R[:,q:q+500]=np.nan_to_num(np.array(RX[:,s.J[q:q+500]]))
    def run(s,k,H,n,w=None,cost=1.,start="2014-01-01",idle=TB,gap=0,log=False,x=None,score=None):
        """k: indices of events; H: sessions held (number or array for all events). Returns daily return, share invested (and the trade returns by event)"""
        g=(s.g if score is None else score)[k]; o=k[np.lexsort((-g,s.i[k]))].astype("i8"); E=len(o); ii=s.i[o].astype("i4").copy(); xx=((s.i[o]+(H if np.isscalar(H) else H[o])) if x is None else x[o]).astype("i4").copy(); jj=s.c[o].astype("i4").copy(); eo=s.eo[o].copy(); hc=(s.hc[o]*cost).copy(); ww=(np.ones(E) if w is None else w[o].astype("f8")).copy(); idle=np.ascontiguousarray(idle,"f8")
        out,inv,tr,last=np.zeros(T),np.zeros(T),np.zeros(E),np.zeros(len(s.J),"i4"); _so.book(T,len(s.J),sess(start),E,P_(jj),P_(ii),P_(eo),P_(hc),P_(xx),P_(ww),n,gap,P_(s.R),P_(idle),P_(out),P_(inv),P_(tr),P_(last))
        if not log: return out,inv
        t=np.full(len(s.g),np.nan); t[o]=tr; return out,inv,t
    def fwd(s,H):
        """return from the fill to the close H sessions later, over IWM (no cost)"""
        L=np.vstack([np.zeros((1,len(s.J)),"f4"),np.cumsum(np.log1p(np.maximum(s.R,-.99)),0,dtype="f8").astype("f4")]); e=np.minimum(s.i+H,T-1); g0=np.where(np.isfinite(s.eo),1/s.eo,1.); f=g0*np.exp(L[e+1,s.c]-L[s.i+1,s.c])-np.exp(LI[e+1]-LI[s.i+1]); return np.where((s.i>=0)&(s.i+H<=T-1),f,np.nan)
BANDS={"50-300":(5e7,3e8),"300-2000":(3e8,2e9),"50-2000":(5e7,2e9)}; VER=[(b,c,H,n) for b in BANDS for c in (.97,.98,.99) for H in (10,21,42) for n in (10,20)]; SIMPLE=VER.index(("50-300",.98,21,20))
def pick(M,y0=2014,top=5,first=2016,last=2026): return {Y:np.argsort(-(M[:,(yr>=y0)&(yr<Y)].mean(1)/M[:,(yr>=y0)&(yr<Y)].std(1)),kind="stable")[:top] for Y in range(first,last+1)}
def chain(M,C,I=None):
    o=np.zeros(T); v=np.zeros(T)
    for Y,k in C.items():
        m=yr==Y; o[m]=M[k][:,m].mean(0)
        if I is not None: v[m]=I[k][:,m].mean(0)
    return (o,v) if I is not None else o
def stats(r,a="2016-01-01",b="2026-12-22"):
    m=(days>=np.datetime64(a))&(days<np.datetime64(b)); x,y=r[m],yr[m]; c=np.cumprod(1+x); n=len(x)/252; by={int(q):float(np.prod(1+x[y==q])-1) for q in np.unique(y)}; best=max(by,key=by.get); w=x[y!=best]; mo=pd.Series(np.log1p(x)).groupby(mon[m]).sum(); wk=pd.Series(np.log1p(x)).groupby(days[m].astype("datetime64[W]")).sum()
    return dict(cagr=100*(c[-1]**(1/n)-1),sh=x.mean()/x.std()*252**.5,sx=(x-TB[m]).mean()/x.std()*252**.5,dd=100*(1-c/np.maximum.accumulate(np.r_[1,c])[1:]).max(),vol=x.std()*1587.45,wo=100*(np.prod(1+w)**(252/len(w))-1),years={k:round(100*v,1) for k,v in by.items()},green=(100*(x>0).mean(),100*(wk>0).mean(),100*(mo>0).mean(),100*x.min()))
def show(nm,r,a="2016-01-01",out=print): s=stats(r,a); out(f"{nm:44s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} xs {s['sx']:.2f} DD {s['dd']:.0f} w/o {s['wo']:.1f} | "+" ".join(f"{v:.0f}" for v in s["years"].values()),flush=True); return s
def diff(r,b,a="2016-01-01"):
    """change against the base on the same days: points a year at equal risk (r scaled to the base's swings), raw points, t on days and months, years better"""
    m=days>=np.datetime64(a); k=b[m].std()/r[m].std(); d=(r-b)[m]; q=(r[m]-TB[m])*k-(b[m]-TB[m]); mo=pd.Series(d).groupby(mon[m]).sum(); y=pd.Series(d).groupby(yr[m]).sum(); return dict(raw=d.mean()*25200,t=d.mean()/d.std()*len(d)**.5 if d.std()>0 else 0,eq=q.mean()*25200,teq=q.mean()/q.std()*len(q)**.5 if q.std()>0 else 0,tm=mo.mean()/mo.std()*len(mo)**.5 if mo.std()>0 else 0,up=int((y>0).sum()),yrs=int((y!=0).sum()))
def dl(r,b,a="2016-01-01"): d=diff(r,b,a); return f"d raw {d['raw']:+.1f} (t {d['t']:+.1f}, months {d['tm']:+.1f}) equal risk {d['eq']:+.1f} (t {d['teq']:+.1f}) years {d['up']}/{d['yrs']}"
def save(nm,r,a="2016-01-01"): m=(days>=np.datetime64(a))&(days<=np.datetime64("2026-12-21")); pd.DataFrame({"date":days[m],"ret":r[m]}).to_csv(ME/f"returns_{nm}.csv",index=False)
def trial(rows):
    """append (family, version, a year, sharpe, note) to trials.csv"""
    import csv
    f=ME/"trials.csv"; new=not f.exists()
    with open(f,"a",newline="",encoding="utf-8") as h:
        w=csv.writer(h)
        if new: w.writerow(["family","version","cagr","sharpe","note"])
        w.writerows(rows)

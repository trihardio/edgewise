"""Listing-short signals straight from a pack of 1h bars, so the same rule runs on any venue. Row d = known at d 00:00 UTC."""
from trade import *
def daily(a):
    d=(a[:,0]//24).astype(int); u,i=np.unique(d,return_index=True); j=np.r_[i[1:],len(d)]-1
    return pd.DataFrame({"o":a[i,1],"h":np.maximum.reduceat(a[:,2],i),"l":np.minimum.reduceat(a[:,3],i),"c":a[j,4],"q":np.add.reduceat(a[:,5],i),"nh":j-i+1},index=u).reindex(range(u[0],u[-1]+1))
def table(D,minqv=3e5):
    """One row per coin-day of life: everything the rule needs, known at that day's open."""
    out=[]
    for k,(a,at,cls) in D.coins.items():
        d=daily(np.asarray(a)); c,h,l=d.c,d.h,d.l; v=(np.log(h/l)/1.665).pow(2).rolling(14,min_periods=4).mean()**.5
        t=pd.DataFrame({"r1":np.log(c/c.shift(1)),"clv":((c-l)/(h-l)).rolling(5,min_periods=3).mean(),"hh5":np.maximum(h.rolling(5,min_periods=4).max()-c,.05*c)/c,"vol":v.clip(lower=.02),"qv":d.q.rolling(14,min_periods=4).median()}).shift(1)
        t["live"]=d.o.notna(); t["age"]=t.index-t.index[0]; t["key"]=k; out.append(t.rename_axis("day").reset_index())
    t=pd.concat(out,ignore_index=True); return t[t.live&(t.qv>minqv)]
def frames(t,mask,dist):
    """-> sig (bool), dist frames for trade.run"""
    s=t[mask]; idx=pd.to_datetime(np.arange(t.day.min(),t.day.max()+1),unit="D",utc=True)
    g=pd.DataFrame({"i":s.day.to_numpy(),"k":s.key.to_numpy(),"d":np.asarray(dist)[mask.to_numpy()]}).pivot(index="i",columns="k",values="d").reindex(range(t.day.min(),t.day.max()+1)); g.index=idx
    return g.notna(),g
def rule(D,t,w=(3,45),clv=.5,dist="hh5",mult=2.,k=1.,gap=0,**kw):
    d=t.hh5.clip(upper=.6) if dist=="hh5" else (mult*t.vol).clip(.05,.6)
    m=(t.age>=w[0])&(t.age<=w[1])&(t.r1<0)&(t.clv<clv); return run(D,*frames(t,m,d),k=k,gap=gap,**kw)

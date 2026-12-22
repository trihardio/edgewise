"""Attacks on Engine A/B using the independent rebuild in mine.py."""
from mine import *
import mine, warnings; warnings.filterwarnings('ignore')
LV=np.array([LEV[a] for a in A])
def acct(E,cost=.0005,fo=None,fi=None,cashmul=1.,btc=None):
    """Real account: shares drift between trades; trade only when the held target E changes (or it is above 100% capital). Fill at next open."""
    fo=(FO if fo is None else fo)[A].values; fi=(FI if fi is None else fi)[A].values; T=(E[A].values/LV); c=cash.values*cashmul
    h=np.zeros(5); m=1.; prev=np.zeros(5); out=np.zeros(len(idx)); turn=0.
    for i in range(1,len(idx)):
        v0=h.sum()+m; h=h*(1+fo[i]); m*=1+c[i]; v=h.sum()+m; tgt=T[i-1]
        ch=np.abs(tgt-prev)>1e-9
        if ch.any():
            n=h.copy(); n[ch]=tgt[ch]*v
            if n.sum()>v: n*=v/n.sum()
            tr=np.abs(n-h).sum(); m+=h.sum()-n.sum()-cost*tr; turn+=tr/v; h=n; prev=tgt.copy()
        h=h*(1+fi[i]); out[i]=(h.sum()+m)/v0-1
    acct.turn=turn; return pd.Series(out,idx)
def rolling(fams,first=2004,cost=.0005,limit=.5,sizes=((1,.4),(1.5,.4),(2,.5),(3,.6),(4,.8)),runner=run,start='1997'):
    BK={(n,k): book(T*k,cap) for n,T in fams.items() for k,cap in sizes}; RT={q:runner(b,cost=cost)[start:] for q,b in BK.items()}
    picks={}; 
    for y in range(first,2027):
        best=None
        for q,r in RT.items():
            p=r[r.index.year<y]; e=(1+p).cumprod(); dd=(1-e/e.cummax()).max(); g=np.log(e.iloc[-1])
            if dd<=limit and (best is None or g>best[0]): best=(g,q)
        picks[y]=best[1] if best else min(RT,key=lambda q:q[1])
    E=pd.concat([BK[picks[first]][:str(first-1)]]+[BK[q].loc[str(y)] for y,q in picks.items()])
    return runner(E,cost=cost)[str(first):],picks,E
def show(n,r): 
    y=(1+r).groupby(r.index.year).prod(); b=y.idxmax(); nb=stats(r[r.index.year!=b]); s=stats(r); print(n.ljust(34),*[f'{k} {float(v)}' for k,v in s.items()],'| ex',b,float(nb['cagr']),flush=True); return s

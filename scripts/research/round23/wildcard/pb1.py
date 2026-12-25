"""Panic Bids: standing buy orders under dollar-backed coins with the idle dollars of the crypto accounts. Hour bars of round 19 (Binance archive). Every fill, by coin and day."""
import numpy as np, pandas as pd; from pathlib import Path
H=Path(__file__).resolve().parent; PEG=H.parents[1]/'round19/events/data/peg'
BACKED='USDCUSDT BUSDUSDT TUSDUSDT USDPUSDT PAXUSDT USDSBUSDT DAIUSDT FDUSDUSDT USDEUSDT XUSDUSDT USD1USDT BFUSDUSDT RLUSDUSDT UUSDT USDSUSDT'.split()
def load(k): 
    b=pd.read_parquet(PEG/f'{k}.parquet'); return b
def fills(k,lv,out=.997,b=None):
    b=load(k) if b is None else b; l,h,o,c,q=(b[x].values for x in ('l','h','o','c','qv')); i=24; r=[]; n=len(b); bid=round(1-lv,4)
    while i<n:
        if l[i]<bid*.999 and q[i]>0:
            px=min(bid,o[i]); e=i+1
            while e<n and h[e]<out*1.0002: e+=1
            e2=min(e,n-1); px2=max(o[e2],out) if e<n else c[e2]; r.append((k,lv,b.index[i],e2-i,px2/px*.998-1,q[i],l[i])); i=e2+1
        else: i+=1
    return r
if __name__=='__main__':
    for k in BACKED+['USTUSDT']:
        try: b=load(k); d=b.index.to_series().diff().dt.total_seconds().div(3600); print(k,str(b.index[0])[:10],str(b.index[-1])[:10],'hours',len(b),'longest hole h',int(d.max()),'flat %.0f%%'%(100*(b.h==b.l).mean()),'low',b.l.min(),'qv/h',int(b.qv.median()))
        except FileNotFoundError: print(k,'no file')
    T=pd.DataFrame([x for k in BACKED+['USTUSDT'] if (PEG/f'{k}.parquet').exists() for lv in (.005,.01,.015,.02,.03,.05,.1,.2,.4) for x in fills(k,lv)],columns='k lv t hours ret qv low'.split()); T.to_parquet(H/'data/pb1.parquet')
    U=T[T.k!='USTUSDT']; g=U.assign(d=U.t.dt.date).groupby('lv'); print(g.agg(n=('ret','size'),days=('d','nunique'),mean=('ret','mean'),worst=('ret','min'),hold=('hours','median'),longest=('hours','max')).round(4).to_string())
    x=U[U.lv==.01]; print('1% fills by year',x.groupby(x.t.dt.year).size().to_dict()); x=U[U.lv==.02]; print('\n'.join(f'{a.k} {str(a.t)[:13]} low {a.low:.3f} {a.hours}h {100*a.ret:+.1f}% vol {a.qv/1e3:.0f}k' for a in x.itertuples()))
    print(T[(T.k=='USTUSDT')].groupby('lv').ret.agg(['size','mean','min']).round(3).to_string())

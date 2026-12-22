"""The brief's hourly forecast as a trade: follow, fade, or follow only while it has lately been right. True out-of-sample predictions 2024-01 to 2026-10.
Position steps to +1/-1 when |smoothed edge| > hi, back to 0 when it falls under lo. Cost per side: BTC 7 bps, alts 15 bps."""
import pandas as pd, numpy as np, itertools
D="../../../../data/results/research/crypto_hourly/"
def run(z,y,hi,lo,c):
    p=np.zeros(len(z)); cur=0
    for i,v in enumerate(z):
        if cur==0 or cur*v<lo: cur=np.sign(v) if abs(v)>hi else 0
        p[i]=cur
    r=p*y-np.abs(np.diff(np.r_[0,p]))*c
    return r,p
def st(r,ix):
    d=pd.Series(r,ix).groupby(ix.floor('D')).sum(); yr=d.groupby(d.index.year).sum()
    return d,dict(sh=round(d.mean()/d.std()*365**.5,2) if d.std()>0 else 0,y=(yr*100).round(1).tolist())
rows=[];best={}
for side,c in(('btc',7e-4),('alts',15e-4)):
    P={h:pd.read_parquet(D+f'test_{side}_{h}.parquet') for h in(1,2,3,4)}
    ix=P[1].index[1:]; y=P[1].y.reindex(ix).fillna(0).values; q=pd.DataFrame({h:P[h].p.reindex(ix) for h in P}).ffill().fillna(.5)-.5
    for name,base in(('h1',q[1]),('mean',q.mean(axis=1))):
        for span,hi,lo,mode in itertools.product((1,6,24,72),(.005,.01,.02,.03,.05),(-.02,0,.005),('follow','fade','lately')):
            z=base.ewm(span=span).mean() if span>1 else base
            if mode=='fade': z=-z
            if mode=='lately':
                ok=(np.sign(q[4])*P[4].y.reindex(ix).fillna(0)).shift(4).rolling(24*14).mean(); z=z*np.sign(ok).fillna(0)
            r,p=run(z.values,y,hi,lo,c); d,s=st(r,ix); rows.append(dict(side=side,sig=name,span=span,hi=hi,lo=lo,mode=mode,turn=np.abs(np.diff(p)).sum()/len(d),**s)); best[len(rows)-1]=d
t=pd.DataFrame(rows); t.to_csv('data/fcast_trials.csv',index=False); print(len(t)); print(t.groupby(['side','mode']).sh.describe()[['mean','max']].round(2))
print(t.sort_values('sh',ascending=False).head(8).round(2).to_string())
X=pd.DataFrame(best); y0=X[X.index.year==2024]
for side in('btc','alts'):
    out=[]
    for Y in(2025,2026):
        tr=X[X.index.year<Y][t.index[t.side==side]]; b=(tr.mean()/tr.std()).idxmax(); z=X.loc[X.index.year==Y,b]; out.append((Y,t.loc[b,['sig','span','hi','lo','mode']].tolist(),round(z.sum()*100,1),round(z.mean()/z.std()*365**.5,2)))
    print(side,out)

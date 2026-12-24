"""The lab's 09:27 test ranks only names that were already in the top 20 a side at the REAL open. What does that hidden knowledge add? Simulated on the full history with the lab's scores and 0.19 ATR noise; then the test's own data."""
import numpy as np,pandas as pd
from pathlib import Path
from cmp import lab,score
H=Path(__file__).resolve().parent; L=H.parent/'ndx_stocks_in_play/data'
x=lab(); x=x[(x.e.abs()<.8)&(x.adv>=1e8)&(x.d>='2017-01-01')]; x=score(x); x['m0']=x.groupby('d').pu.rank(pct=True)+x.groupby('d').gu.rank(pct=True); T=lambda z:f'{z.mean()*1e4:6.1f} t {z.mean()/z.std()*len(z)**.5:4.1f}'
def pick(v,rk,M,lo,hi): s=lo[lo.groupby('d')[rk].rank(method='first')<=M]; l=hi[hi.groupby('d')[rk].rank(method='first',ascending=False)<=M]; return -s.groupby('d').e.mean(),l.groupby('d').e.mean()
s=x[~x.noshort]; lo=s[s.groupby('d').m0.rank(method='first')<=20]; hi=x[x.groupby('d').m0.rank(method='first',ascending=False)<=20]
for M in (5,7):
    for n,rk,a,b in (('real open','m0',s,x),('09:27 noise, every name','m2',s,x),('09:27 noise, only real top 20','m2',lo,hi)): p,q=pick(x,rk,M,a,b); print(f'all US $100m+ M{M} {n:32s} short',T(p),'long',T(q),'both',T((p+q).dropna()))
r=pd.read_parquet(L/'rerank.parquet'); r=r[r.adv>=1e8]; print('test rows',len(r),'days',r.d.nunique(),'names a day',round(len(r)/r.d.nunique(),1),'with a pre-market trade',r.e.notna().mean().round(2)); w=(1/r.e-1)/r.atr; k=w.notna()
print('move 09:27 to open in ATR: sd',round(w.std(),3),'10/90%',w.quantile([.1,.9]).round(3).tolist(),'| corr with the later open-to-close/ATR',round(np.corrcoef(w[k],(r.oc/r.atr)[k])[0,1],3),'| corr with the gap',round(np.corrcoef(w[k],(r.xg/r.atr)[k])[0,1],3))

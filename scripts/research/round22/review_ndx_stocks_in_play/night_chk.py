"""Night book under stress: the closing price is not known when the order goes in, borrow is dear, a few nights carry it, SPY instead of the shorts. Own trees and the lab's trees, every row, true price $5+."""
import numpy as np,pandas as pd
from pathlib import Path
import night as N, fit as F
from day import sr,stat
import pyarrow.parquet as pq
H=Path(__file__).resolve().parent; D=H/'data'; L=H.parent/'ndx_stocks_in_play/data'
r=pd.read_parquet(L/'night_rr.parquet'); r=r[(r.f.notna())&((r.f-1).abs()<.1)]; w=(r.f-1)/r.atr; SD=w.std(); print('move 15:49 to the close in ATR: sd',round(SD,3),'10/90%',w.quantile([.1,.9]).round(3).tolist(),'nights',r.d.nunique())
def variants(x,nm,k,m):
    x=x[x.adv>=m]; a,b,s,l=N.book(x,k,parts=True); z=((a+b)/2-.001).dropna(); z=z[z.index>='2015']; f=lambda q:q[q.index>='2015']
    print('\n==',nm,f'{k} a side, ${m/1e6:.0f}m+'); print(stat(z,'as claimed, fixed version')); print(stat(f((a-.0008+b)/2-.001).dropna(),'  borrow 22% a year on every short')); h=f(b.reindex(z.index)*.5-.0005-.0001); print(stat(h,'  longs against SPY, no shorts')); print(stat(h[h.index.year!=2020],'    without 2020'))
    for n in (10,30): print(f'  without the best {n} nights',stat(z.drop(z.nlargest(n).index)).split('|')[0])
    y=z[z.index>='2021-07']; print('  since July 2021',stat(y))
    return s,l
x=N.mine(); x=x[N.true_price(x)>=5]; s,l=variants(x,'own trees',3,1e8); g=l[l.d.dt.year==2020]; print('  2020 longs: names',g.sym.nunique(),g.groupby('sym').e.agg(['size','sum']).sort_values('sum',ascending=False).head(10).round(2).to_dict('index'))
y=N.lab(); y=y[N.true_price(y)>=5]; s,l=variants(y,"lab's trees",3,5e7); print('  shorts, days since the last one: names',s.sym.nunique(),'top',s.sym.value_counts().head(12).to_dict()); del y
# own trees on a price of 15:49: every fact that uses the close is moved by the measured noise, the fill stays the close
rng=np.random.default_rng(4); out=[]
for yr in range(2013,2027):
    z=np.load(D/f'night_{yr}.npz',allow_pickle=True); v=F.load('night',yr,yr); v=v[v.adv>=1e8].reset_index(drop=True); e=1+rng.normal(size=len(v))*SD*v.atr.values; c=v.c.values*e; t=v.copy(); hi,lo=np.maximum(v.h,c),np.minimum(v.l,c); A=v.atr*v.pc
    t['rng0'],t['clv0'],t['ret0'],t['day0'],t['low0']=(hi-lo)/A,(c-lo)/(hi-lo).replace(0,np.nan),(c/v.pc-1)/v.atr,(c/v.o-1)/v.atr,lo/v.pc-1; t['rv0']=v.rv0*.9
    for a,b in (('r5n','r5'),('r20n','r20'),('hhn','hh')): t[a]=(1+v[b])*c/v.pc-1
    o=v[['sym','d']].copy(); o['s2']=F.gb_pred(F.codes(F.night_x(t),list(z['E'])),(z['f'],z['b'],z['v'])); out.append(o)
o=pd.concat(out); cal=np.sort(pd.read_parquet(D/'p.parquet',columns=['d']).d.unique()); o['d']=o.d.map(dict(zip(cal[:-1],cal[1:]))); q=x.merge(o,on=['sym','d']); q['s']=q.s2; variants(q,'own trees on a 15:49 price (close + noise, 90% of the volume)',3,1e8)

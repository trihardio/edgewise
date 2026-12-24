"""Real auction prices, own reading: loss of the bar's open by pick, and the lab's own candidates paid at the auction, for 5, 7 and 10 a side."""
import glob,numpy as np,pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'; L=H.parent/'ndx_stocks_in_play/data'
q=pd.read_parquet(D/'tick.parquet'); sc=q.r.where((q.r-1).abs()>.03,1.); q['fr']=q.ax/sc/q.o; q['fr']=q.fr.fillna(1); q['loss']=q.side*(q.fr-1)*1e4
T=lambda z:f'{z.mean():6.1f} t {z.mean()/z.std()*len(z)**.5:4.1f}'
print('loss bps a candidate, day means',T(q.groupby('d').loss.mean()),'| without the 1% largest each way',round(q.loss.clip(*q.loss.quantile([.01,.99])).mean(),2),'| median',q.loss.median().round(2)); print('by year',q.groupby(q.d.dt.year).loss.mean().round(1).to_dict())
z=q.asz/q.v; print('prints under 0.1% of the day volume',round((z<.001).mean(),3),'loss there',round(q.loss[z<.001].mean(),1),'elsewhere',round(q.loss[z>=.001].mean(),1))
a=pd.read_parquet(L/'auction4.parquet'); a['d']=a.d.astype('datetime64[us]'); k=[pd.read_parquet(L/f'pred{i}.parquet',columns=c,filters=[('d','>=',pd.Timestamp('2022-01-01'))]) for i,c in ((3,['sym','d','pun','oc','adv']),(4,['sym','d','gun']))]; m=k[0].merge(k[1],on=['sym','d']); m=m[(m.oc.abs()<.8)&(m.adv>=5e7)]; m['mix']=m.groupby('d').pun.rank(pct=True)+m.groupby('d').gun.rank(pct=True); m['d']=m.d.astype('datetime64[us]')
o=a.merge(m[['sym','d','mix']],on=['sym','d'],how='left').merge(q[['sym','d','fr']].rename(columns={'fr':'myfr'}),on=['sym','d'],how='left'); print('candidates',len(o),'ranked',o.mix.notna().sum(),'my auction equals the lab\'s',((o.myfr/o.fr-1).abs()<1e-4).mean().round(3))
o['rk']=(o.mix*-o.side).groupby([o.d,o.side]).rank(method='first'); days=pd.Index(sorted(o.d.unique())); o['r1']=o.c/o.o/o.myfr-1-o.sday; o['r0']=o.c/o.o-1-o.sday
for M in (5,7,10):
    for g in (0,10):
        for n,e,r in (('bar',o.e0,o.r0),('auction',o.e1,o.r1)):
            ok=(o.rk<=M)&(o.side*e>g); p=(o.side*r-.001)[ok]; f=lambda w:p[w].groupby(o.d[ok][w]).sum().reindex(days).fillna(0)/(2*M)*1e4; s=o.side[ok]<0; print(f'M{M} g{g} {n:8s} net bps a day',T(f(s|~s)),'| shorts',T(f(s)),'| longs',T(f(~s)),'| fills',round(ok.sum()/len(days)/(2*M),2))

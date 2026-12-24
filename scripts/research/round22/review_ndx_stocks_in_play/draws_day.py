"""Own day models (day2: with the lab's extra facts), five draws of the measured 0.19 ATR miss of the 09:27 price; true price $5+; Nasdaq names; rolling chain with the auction loss."""
import sys,numpy as np,pandas as pd,pyarrow.parquet as pq,fit as F,cmp as C
from day import sr,stat
from night import true_price
D=C.D; side=sys.argv[1]; O=[]
for yr in range(2013,2027):
    z=np.load(D/f'{side}_{yr}.npz',allow_pickle=True); v=F.load(side,yr,yr); v=v[(v.adv>=5e7)].reset_index(drop=True); fx=F.day2_x if side=='day2' else F.day_x; o=v[['sym','d','adv','atr','raw','gap','nq']].copy(); o['e']=v.oc-v.sday; o['plow']=pq.read_table(D/'p.parquet',columns=['sym','d','plow'],filters=[('d','>=',pd.Timestamp(f'{yr}-01-01')),('d','<',pd.Timestamp(f'{yr+1}-01-01')),('adv','>=',5e7)]).to_pandas().merge(o[['sym','d']],on=['sym','d'],how='right').plow.values
    o['noshort']=(o.plow<=-.10)|(o.gap<=-.08); E,Q=list(z['E']),list(z['Q']); T=(z['f'],z['b'],z['v'])
    def sc(g): X=fx(v,g); return F.gb_pred(F.codes(X,E),T),F.ridge_pred(F.codes(X,Q),z['w'])
    ok=(true_price(o)>=5); a,b=sc(v.gap.values); m=lambda q:q-pd.Series(q).groupby(o.d.values).transform('mean').values; o['x0']=(m(a)+m(b))/2*o.atr.values*1e4
    for i in range(5): a,b=sc(v.gap.values+np.random.default_rng(100*i+yr).normal(size=len(v))*.19*v.atr.values); o[f'n{i}']=pd.Series(a).groupby(o.d.values).rank(pct=True).values+pd.Series(b).groupby(o.d.values).rank(pct=True).values
    O.append(o[ok&o.nq]); 
x=pd.concat(O,ignore_index=True); Z=pd.DataFrame({i:C.run(x,f'{side} own, 0.19 ATR, draw {i}',f'n{i}') for i in range(5)}); g=Z.apply(lambda z:(1+z).prod()**(252/len(z))-1); print('MEAN cagr',round(g.mean()*100,1),'SR',round(Z.apply(sr).mean(),2)); m=(g-g.mean()).abs().idxmin(); Z[m].rename_axis('date').rename('ret').to_csv(D/f'{side}_own_mean_draw.csv'); print('saved draw',m)

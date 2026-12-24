"""Final tables: own models with the lab's extra facts (day2), one limit price an order, night on a 15:49 price, comparison with the lab's csv, sameness of the corrected files."""
import numpy as np,pandas as pd
from pathlib import Path
import day as Y, night as N, cmp as C  # cmp.py of this folder
from day import sr,stat,chain
H=Path(__file__).resolve().parent; D=H/'data'; LAB=H.parent/'ndx_stocks_in_play'
# 1 own models, second version
A=[]
import pyarrow.parquet as pq
for y in range(2013,2027):
    p=pd.read_parquet(D/f'pr_day2_{y}.parquet'); x=pq.read_table(D/'p.parquet',columns=['sym','d','adv','atr','raw','oc','sday','gap','plow','nq'],filters=[('d','>=',pd.Timestamp(f'{y}-01-01')),('d','<',pd.Timestamp(f'{y+1}-01-01')),('adv','>=',5e7)]).to_pandas().merge(p,on=['sym','d']); A.append(x)
x=pd.concat(A,ignore_index=True); x=x[N.true_price(x)>=5]; x['e']=x.oc-x.sday; x['noshort']=(x.plow<=-.10)|(x.gap<=-.08)
m=lambda q:x[q]-x.groupby('d')[q].transform('mean'); x['x0']=(m('t0')+m('r0'))/2*x.atr*1e4
for k in '12': x['m'+k]=x.groupby('d')['t'+k].rank(pct=True)+x.groupby('d')['r'+k].rank(pct=True)
C.run(x[x.nq],'day2 own models + lab facts, noise .11','m1',save='day_own2_C.csv'); C.run(x[x.nq],'day2 own, noise .19','m2',save='day_own2_D.csv'); del x,A
# 2 one limit price
l=pd.concat([pd.read_parquet(D/f'lim_{y}.parquet') for y in range(2013,2027)]); q=pq.read_table(D/'p.parquet',columns=['sym','d','raw'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas(); l=l.merge(q,on=['sym','d'],how='left'); l=l[N.true_price(l.fillna({'raw':99}))>=5]
days=pd.Index(np.sort(q.d.unique())); l['rk']=(l.m2*-l.side).groupby([l.d,l.side]).rank(method='first'); l['x0']=(l.gu+l.pu-l.mp)/2*l.atr*1e4; T={}
for M in (5,7,10):
    for g in (0,10,20):
        for n,ok in (('model at the open',l.side*l.x0>g),('one limit price',np.where(l.side<0,l.xg>=l[f'L{g}'],l.xg<=l[f'L{g}']))):
            v=l[(l.rk<=M)&ok]; r=(v.side*v.oc-.001-.0084*v.atr).groupby(v.d).sum().reindex(days).fillna(0); c=lambda s:(v.side==s).groupby(v.d).sum().reindex(days).fillna(0); T[f'M{M}g{g}',n]=(r-.0002*(c(1)-c(-1)).abs())/(2*M)
T=pd.DataFrame(T)
for n in ('model at the open','one limit price'): t=T.xs(n,axis=1,level=1); f,pk=chain(t); z=f(t); print(stat(z,f'fill: {n}')); print('   picks',' '.join(pk.values()))
z.rename_axis('date').rename('ret').to_csv(D/'day_limit.csv')
# 3 night at 15:49
y=N.lab(); y=y[N.true_price(y)>=5]; N.run(y,'lab night trees, exact close'); y['s']=y.gn2; zn=N.run(y,'lab night trees, 15:49 price',save='night_1549.csv')
# 4 against the lab's files
for a,b in (('returns_opening_auction_pairs.csv','day_limit.csv'),('returns_opening_auction_pairs.csv','day_own2_D.csv'),('returns_overnight_auction_pairs.csv','night_1549.csv'),('returns_overnight_auction_pairs.csv','night_own_true.csv')):
    u=pd.read_csv(LAB/a,index_col=0,parse_dates=True).ret; v=pd.read_csv(D/b,index_col=0,parse_dates=True).ret; j=pd.concat([u,v],axis=1).dropna(); print('corr',a,b,round(j.corr().iloc[0,1],2),len(u),len(v),len(j))

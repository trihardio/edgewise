"""Lab's night trees ranked on a 15:49 price; and does the noisy rank hurt at every size?"""
import pandas as pd, night as N
from day import stat
y=N.lab(); y=y[N.true_price(y)>=5]; N.run(y,'lab night trees, exact close',save='night_lab_exact.csv'); y['s']=y.gn2; N.run(y,'lab night trees, 15:49 price',save='night_1549.csv')
u=pd.read_csv(N.H.parent/'ndx_stocks_in_play/returns_overnight_auction_pairs.csv',index_col=0,parse_dates=True).ret
for f in ('night_lab_all','night_1549','night_own_true'):
    v=pd.read_csv(N.D/f'{f}.csv',index_col=0,parse_dates=True).ret; j=pd.concat([u,v],axis=1).dropna(); print('corr with the lab file',f,round(j.corr().iloc[0,1],2),len(u),len(v)); d=(j.iloc[:,0]-j.iloc[:,1]); print('   largest gaps',[(str(a)[:10],round(b*100,1)) for a,b in d[d.abs().nlargest(5).index].items()], 'days equal',(d.abs()<1e-5).mean().round(2))

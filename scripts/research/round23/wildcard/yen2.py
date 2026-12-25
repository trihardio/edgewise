"""Pay Day Yen: third price source (Dukascopy minutes 2015 to August 2026), Tokyo holidays by period, size of the minute-by-minute miss."""
from fxlib import *; from jpcal import *
from fx6 import P,K,go,J,yr
f=lambda v:'%+5.2f/%+4.1f(%d)'%st(v); S=pd.read_parquet(H/'data/spread.parquet'); Q=np.log(S.drop_duplicates(['day','hm']).pivot(index='day',columns='hm',values='o').reindex(J)); pay=go.values>0; w=pay&(J>='2015-01-01')&(J<'2026-09-01')
for a,b in (('08:00','09:54'),('09:55','10:15'),('09:55','10:20'),('09:54','10:20')): u=P[b]-P[a]; v=Q[b]-Q[a]; print(a,b,'our bars',f(u[w]),'Dukascopy',f(v[w]),'other days',f(u[~pay&(J>='2015-01-01')]),f(v[~pay&(J>='2015-01-01')]),'daily correlation %.3f'%u[w].corr(v[w]))
p=pd.read_parquet(H/'data/uj.parquet'); C=Clock(p); B=pd.bdate_range('2001-01-04','2026-12-10'); B=B[~B.strftime('%m-%d').isin(['12-25','01-01'])]; no=B[~B.isin(J)]; k=lambda t:C.at('Asia/Tokyo',no,t).USDJPY
for a,b in (('08:00','09:55'),('08:00','12:00'),('09:55','10:20'),('09:00','15:00')): v=k(b)-k(a); print('Tokyo shut',a,b,*[f(v[(no.year>=x)&(no.year<=y)]) for x,y in ((2001,2008),(2009,2016),(2017,2026))])
s=S[S.day.isin(J[pay])&S.hm.isin(['08:00','09:54','09:55','10:15','10:20'])]; print('full spread bp on pay days: mean, 95th percentile'); print(s.groupby([s.day.dt.year,'hm']).sp.agg(lambda x:'%.2f/%.2f'%(x.mean(),x.quantile(.95))).unstack().to_string())

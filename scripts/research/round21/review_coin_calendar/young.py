import sys; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from sim import *
t=pd.read_csv(R+'my_events.csv',parse_dates=['t']); t=t[t.age<60]
fr=dict(zip(*[pd.read_csv('scripts/research/round20/statarb/data/coins.csv')[c] for c in('symbol','fund_real')]))
print('sym age | first-hour low/open-1, +1h,+6h,+24h,+168h price moves | qv first hour $m | sum funding 168h % | fund_real')
Y=[]
for r in t.itertuples():
    p=px(r.i);h=r.h;d=pd.read_parquet(f'scripts/research/round16/p2_data/binance/1h/{r.sym}.parquet').reindex(ix[h:h+1]); g=lambda k:round(100*(p[min(h+k,n-1)]/p[h]-1),1)
    fs=100*np.asarray(F[r.i,h+1:h+169]).sum(); print(f'{r.t:%y-%m-%d}',r.sym[:-4],round(r.age,2),'|',round(100*(d.low.iloc[0]/d.open.iloc[0]-1),1),g(1),g(6),g(24),g(168),'|',round(Q[r.i,h]/1e6,1),'|',round(fs,2),fr.get(r.sym))

from a2_sets import *
Ts={'base':pd.read_parquet(HERE/'data/base_T.parquet')}
S=sum(N[k].fillna(0) for k in ('tkM','fuM')).where(N['tk7'].notna()); Ts['tkM+fuM']=book(P,S)
for n,T in Ts.items():
    line(n+' taker',pnl(P,T),'a4',"2021-01-01")
    for w in ('1h','4h','8h'):
        line(f'{n} maker {w}',pnl_maker(P,T,w),'a4',"2021-01-01")
        a,b_=pnl_maker(P,T,w,parts=True); print('   cost %/yr maker, taker:',(a['2021':].mean()*36500).round(2),(b_['2021':].mean()*36500).round(2), 'by yr',(a.groupby(a.index.year).mean()*36500).round(1).tolist())

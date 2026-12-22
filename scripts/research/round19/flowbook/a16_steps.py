"""What each step adds, on the hindsight-free chain and on v2."""
from core import *
P=Panel(); L=lambda k:pd.read_parquet(HERE/f'data/T_{k}.parquet').astype(float); b=pd.read_parquet(HERE/'data/base_T.parquet').astype(float); Q=L('trend')
f=lambda X:band(P,vol_target(P,X),.002)
for nm,X in(('live',b),('blind',L('blind_t2')),('v2',L('v2'))):
    line(nm+' alone',pnl(P,X),'a16','2022'); line('  + trend',pnl(P,X+Q),'a16','2022'); line('  + vol target + band',pnl(P,f(X+Q)),'a16','2022'); line('  + resting orders',pnl_maker(P,f(X+Q)),'a16','2022')
line('trend alone at 15% vol',pnl(P,vol_target(P,Q)),'a16','2022')
A=f(L('v2')+Q); x=pnl(P,A)['2022':]; h=lambda s:s.mean()/s.std()*365**.5
print('halves',round(h(x[:'2024-06']),2),round(h(x['2024-07':]),2),'last 12m',round(h(x['2025-12':]),2),'rolling 12m min return %',round(((1+x).rolling(365).apply(np.prod,raw=True)-1).min()*100,1))
print('long side, short side % a year',[(round((A.shift(1).clip(**k)*P.net)['2022':].sum(axis=1).mean()*36500,1)) for k in({'lower':0},{'upper':0})])

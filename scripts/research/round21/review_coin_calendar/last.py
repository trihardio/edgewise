import sys; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from sim import *
for f in('mine','labevents','reopen_fade_corrected'):
    r=pd.read_csv(R+f'returns_{f}.csv',index_col=0,parse_dates=True).ret; print(f,stats(r),'last',r.index[-1].date(),'best 5 days share',round(np.sort(r)[-5:].sum()/r.sum(),2))
l=pd.read_csv(R+'../coin_calendar/returns_reopen_fade.csv',index_col=0,parse_dates=True).ret; a=pd.read_csv(R+'returns_labevents.csv',index_col=0,parse_dates=True).ret
print('lab file',stats(l),yrs(l),'daily corr with my run of its events',round(l.corr(a),3),'with mine',round(l.corr(pd.read_csv(R+'returns_mine.csv',index_col=0,parse_dates=True).ret),3))
M=pd.read_parquet(P+'grid_mine.parquet') if 0 else None

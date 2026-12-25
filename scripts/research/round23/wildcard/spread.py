"""Quoted spread and open of dollar/yen by Tokyo minute, 2015 to August 2026. The copy's 'UTC' stamp is New York time (clk3.py): repaired here."""
from fxlib import *; from jpcal import *
S=[]
for f in sorted((H/'data/lop').glob('*.parquet')):
    d=pd.read_parquet(f); d=d if 'minute' in d.columns else d.reset_index(); i=pd.DatetimeIndex(d.minute); i=(i.tz_localize(None) if i.tz is not None else i).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').tz_convert('Asia/Tokyo').tz_localize(None)
    k=np.asarray(i.notna())&np.asarray(i.hour>=7)&np.asarray(i.hour<16); d=d[k]; i=i[k]; S.append(pd.DataFrame(dict(day=i.normalize(),hm=i.strftime('%H:%M'),sp=(1e4*d.spread_avg/d.close).values,o=d.open.values)))
S=pd.concat(S).drop_duplicates(['day','hm']); S.to_parquet(H/'data/spread.parquet'); J=bank_days('2015-01-01','2026-08-31'); g=J[(gotobi(J)>0).values]; print('months',len(list((H/'data/lop').glob('*.parquet'))),'days',S.day.nunique())
T=['08:00','09:00','09:50','09:54','09:55','09:56','10:15','10:30','11:00']; s=S[S.day.isin(g)&S.hm.isin(T)]; print('full spread bp on pay days: mean/95th percentile'); print(s.groupby([s.day.dt.year,'hm']).sp.agg(lambda x:'%.2f/%.2f'%(x.mean(),x.quantile(.95))).unstack()[T].to_string())

import pandas as pd,glob,numpy as np
T='scripts/research/round20/asia_stocks/data/tw/'; L='scripts/research/round21/monthly_sales/data/'
fs=sorted(glob.glob(T+'yahoo/*')); print(len(fs),fs[:2],fs[-1])
x=[f for f in fs if '2330' in f][0]; print(x)
d=pd.read_parquet(x) if x.endswith('parquet') else None
print(d.head(2).to_string() if d is not None else open(x).read()[:300])
d=pd.read_parquet(L+'pe_otc.parquet'); print(d.shape,d.head(2).to_string())
import os
y={os.path.basename(f)[:4] for f in fs}; p={f[-12:-8] for f in glob.glob(L+'px/*')}; m={f[-12:-8] for f in glob.glob(L+'pxfm/*')}
print(len(y),len(p),len(m),len(y&p),len(y&m),len(p&m),len(y|p|m))
U=set()
for b in('sii','otc'):
    q=pd.read_parquet(f'scripts/research/round20/review_asia_stocks/data/px_{b}.parquet',columns=['date','code','val','fm','close']); q=q[q.fm>='2012-01']
    s=q[q.date==q.groupby('fm').date.transform('min')]; n=set(s[s.val>=1e7].code); print(b,len(n),len(n-(y|p|m)),sorted(n-(y|p|m))[:20]); U|=n
    e=pd.concat([pd.read_parquet(T+('x' if b=='sii' else 'ox')+'_div.parquet')]); print(e.tail(2).to_string())
c=pd.read_parquet(L+'pxfm/1589.parquet'); print(c.tail(3))
c=pd.read_parquet(T+'x_cut.parquet'); print(c.tail(2).to_string()); 
s=pd.read_parquet('scripts/research/round20/review_asia_stocks/data/fm_sales.parquet'); print(s.code.nunique(), s.revenue_year.min(),s.revenue_year.max())

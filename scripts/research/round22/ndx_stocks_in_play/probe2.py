import sys, json, time; sys.path.insert(0,'src')
import pandas as pd
from lemma.data import lse
c=lse.client(); U=lambda: c.usage()['rows']['used_today']
def t(name,f):
    a=U(); s=time.time()
    try: r=f()
    except Exception as e: print(name,'ERR',str(e)[:200]); return
    b=U(); print(name, 'rows used',b-a, 'secs',round(time.time()-s,1), str(r)[:350]); return r
t('est5m1d',lambda:c.estimate('us_stocks','NVDA','5m','2024-02-22','2024-02-22'))
t('est1m10y',lambda:c.estimate('us_stocks','NVDA','1m','2017-01-01','2026-12-01'))
t('est5m10y',lambda:c.estimate('us_stocks','NVDA','5m','2017-01-01','2026-12-01'))
t('estall',lambda:c.estimate('us_stocks',None,'1d','2024-02-22','2024-02-22'))
r=t('rows1m1d',lambda:c.rows('us_stocks','NVDA','1m','2024-02-22','2024-02-22'))
d=pd.DataFrame(r); print(len(d)); print(d.iloc[[0,1,-1]].to_string()); 
x=t('ds',lambda:c.dataset_export('us_stocks','NVDA','5m','2024-01-01','2024-03-31',hour_start=9,hour_end=10,timezone='America/New_York',dest='ds.csv'))
if x: d=pd.read_csv(x); print(len(d), list(d.columns)); print(d.iloc[[0,1,-1]].to_string())

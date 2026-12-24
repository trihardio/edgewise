import sys, json, time; sys.path.insert(0,'src')
import pandas as pd
from lemma.data import lse
c=lse.client(); U=lambda: c.usage()['rows']['used_today']
print(U(), time.strftime('%T')); time.sleep(4); print(U())
for s,a,b in [('NVDA','2024-02-22T14:30:00','2024-02-22T21:00:00'),('GME','2021-01-28T14:30:00','2021-01-28T21:00:00'),('SPY','2017-03-01T14:30:00','2017-03-01T21:00:00')]:
    u=U()
    try:
        d=pd.DataFrame(c.rows('us_stocks',s,'1m',a,b)); print(s,len(d),d.time.min(),d.time.max(),'used',U()-u); print(d.iloc[[0,1,2,-1]].to_string(header=False))
    except Exception as e: print(s,'ERR',str(e)[:300])
print(U(), time.strftime('%T'))

import sys, time; sys.path.insert(0,'src')
import pandas as pd
from lemma.data import lse
c=lse.client(); U=lambda: c.usage()['rows']['used_today']
import tempfile
for tf,a,b in (('1m','2024-01-01','2024-01-31'),('5m','2024-01-01','2024-03-31')):
    for k in range(6):
        try:
            u=U(); f=c.dataset_export('us_stocks','TSLA',tf,a,b,hour_start=9,hour_end=9,timezone='America/New_York',format='parquet',dest=f'{tempfile.gettempdir()}/ds_{tf}.parquet'); v=U(); d=pd.read_parquet(f); print(tf,len(d),'used',v-u,d.time.min(),d.time.max()); break
        except Exception as e: print(str(e)[:160]); time.sleep(3)

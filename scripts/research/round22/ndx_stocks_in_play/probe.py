import sys, json; sys.path.insert(0,'src')
import pandas as pd
from lemma.data import lse
c=lse.client()
rows=c.pairs('us_stocks')
print(len(rows)); print(json.dumps(rows[:2],default=str)[:1500])
d=pd.DataFrame(rows); d.to_parquet(__file__.replace('probe.py','data/pairs.parquet')); print(d.dtypes.to_string())
print(json.dumps(c.overview('us_stocks','AAPL'),default=str)[:900])
print(json.dumps(c.tables('us_stocks'),default=str)[:1800])

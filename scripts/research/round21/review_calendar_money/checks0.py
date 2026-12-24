import json,os,pandas as pd,numpy as np
from rebuild import *
p=px('TLT'); print(p.index[0],p.index[-1],len(p)); r=p['Adj Close'].pct_change()
print('max',r.abs().nlargest(5).round(3).to_dict()); print('flat by yr',(r==0).groupby(p.index.year).sum().to_dict())
import glob
for f in sorted(glob.glob('../../../../data/cache/NASDAQ-TLT_1d_*.csv')):
    d=pd.read_csv(f); print(f[-30:],d.columns.tolist()[:7],len(d),d.iloc[0,0],d.iloc[-1,0])
j=json.load(open('../../round20/attention/data/etf/TLT.json')); print(type(j),str(j)[:300])
lab=pd.read_csv('../calendar_money/returns_auction_clock.csv',index_col=0,parse_dates=True).ret
if os.path.exists('returns_rebuild.csv'):
    m=pd.read_csv('returns_rebuild.csv',index_col=0,parse_dates=True).ret; z=pd.concat([lab,m],axis=1).dropna(); print('corr with lab',z.corr().iloc[0,1],lab.index[-1],m.index[-1])

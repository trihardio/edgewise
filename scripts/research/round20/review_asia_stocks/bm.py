import json,pandas as pd,numpy as np
j=json.load(open('data/y_0050.TW.json'))['chart']['result'][0]; q=j['indicators']; t=pd.to_datetime(np.array(j['timestamp'])+28800,unit='s').normalize()
x=pd.DataFrame(dict(c=q['quote'][0]['close'],a=q['adjclose'][0]['adjclose']),t).dropna(); r=x.pct_change(); print(len(x),x.index[0]); print(pd.concat([x,r.add_suffix('_r')],axis=1)[(r.a.abs()>.11)].to_string())
j=json.load(open('data/y_%5ETWII.json'))['chart']['result'][0]; c=pd.Series(j['indicators']['quote'][0]['close'],pd.to_datetime(np.array(j['timestamp'])+28800,unit='s').normalize()); print(c.tail(8).to_string()); print(c.isna().groupby(c.index.year).sum().to_dict())
for e in('main','tpex'):
    s=pd.read_csv(f'../asia_stocks/returns_tw_sales_{e}.csv',index_col=0,parse_dates=True).ret; print(e,s.tail(9).round(4).to_dict())
d=pd.read_parquet('../asia_stocks/data/tw/px_2026-12.parquet'); d=d[d.code.str.fullmatch(r'[1-9]\d{3}')]; print(sorted(d.date.dt.strftime('%m-%d').unique()))
C=d.pivot(index='date',columns='code',values='close'); print((C.pct_change().median(axis=1)*100).round(2).to_dict())

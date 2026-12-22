import pandas as pd, numpy as np
x=pd.read_parquet('data/fund_events.parquet'); x=x[x.qv24>1e6]
x['y']=x.t.dt.year; b=pd.cut(x.rate,[-1,-.015,-.01,-.005,-.003,-.002,.002,.003,.005,.01,1])
ks=[1,2,4,8,16,32,96]
print((x.groupby(b,observed=True)[['p1']+[f'r{k}' for k in ks]].mean()*100).round(2).assign(n=x.groupby(b,observed=True).size(),days=x.groupby(b,observed=True).t.apply(lambda s:s.dt.date.nunique())).to_string())
q=x[x.rate<-.005].copy(); 
for k in ks[1:]: q[f'd{k}']=(1+q[f'r{k}'])*q.o0/q.o1-1   # entered one bar later
print((q.groupby(['y'])[['rate','r1','r2','r4','r8','r16','d4','d8','d16']].mean()*100).round(2).assign(n=q.groupby('y').size()).to_string())
print((q.groupby(['gap'])[['rate','r1','r2','r4','r8','r16','d4','d8','d16']].mean()*100).round(2).assign(n=q.groupby('gap').size()).to_string())

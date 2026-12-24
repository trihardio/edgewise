import pandas as pd,numpy as np
R='scripts/research/round21/review_coin_calendar/'
t=pd.read_csv(R+'trades168_mine.csv',parse_dates=['t']);s=t.sort_values('net')
f=lambda x:x[['t','sym','net','age','src','kind']].assign(t=x.t.dt.strftime('%y-%m-%d %H')).round(3).to_string(index=False,header=False)
print(f(s.tail(14)));print(f(s.head(6)))
print('drop top5',s.net[:-5].mean(),'top10',s.net[:-10].mean(),'median',s.net.median())
for a,g in t.groupby(pd.cut(t.age,[-1,2,30,60,200,3000])): print(a,len(g),round(g.net.mean(),3),round(g.net.mean()/g.net.std()*len(g)**.5,2))
print(t.groupby(['src','kind']).net.agg(['count','mean','median','std']).round(3))

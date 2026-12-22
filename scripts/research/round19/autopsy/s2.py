from slice import *
d=t[(t.mkt=='crypto')]
print(g(d,['day','spec']).replace('strategies/',''))
d=d[d.spec=='limit:intraday']
u=pd.read_csv('data/unfilled.csv'); u=u[u.mkt=='crypto']
print(u.groupby(['spec','reason'],dropna=False).size())

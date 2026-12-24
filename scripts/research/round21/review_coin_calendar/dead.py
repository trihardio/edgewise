import sys; sys.argv=['x','0']; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from stress import *
for r in b.itertuples():
    h=int((r.utc-ix[0])/pd.Timedelta('1h')); c=[i for i in S.get(r.cs,[]) if 0<=h<n]
    if not any(Q[i,h]>0 for i in c): print(str(r.utc)[:13],r.cs,'age',round(r.age),'lab net',r.net168,[(syms[i],float(Q[i,h]),float(O[i,h])) for i in c],r.title[:70])
print([ (str(r.t)[:13],r.sym,round(r.net,3)) for r in pd.read_csv(R+'trades168_mine.csv').itertuples() if r.sym in('HEIUSDT',)])

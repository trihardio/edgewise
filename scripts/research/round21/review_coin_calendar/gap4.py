import sys; sys.argv=['x','0']; sys.path.insert(0,'scripts/research/round21/review_coin_calendar')
from stress import *
a,t=sim(prep(L),'any',168,'be','eq'); t=t[t.t.dt.year==2025]; l=pd.read_csv(R+'lab2025.csv'); t['k']=t.t.dt.strftime('%Y-%m-%d %H')+t.sym; l['k']=l.t+l.c
print(len(t),len(l),t.net.mean(),l.net.mean()); m=t.merge(l,on='k',how='outer',suffixes=('','_l')); m['d']=m.net-m.net_l; print(m[(m.d.abs()>.01)|m.d.isna()][['k','net','net_l','w']].round(3).to_string())

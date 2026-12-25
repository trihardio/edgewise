"""Gold by hour of the Shanghai clock, 2009 to March 2025, bp a day / t, and by weekday for the best block."""
from fxlib import *
h=hist('xauusd'); c='XAUUSD'; s=h[c+'_o'].dropna(); s=s[(np.log(s/s.rolling(31,center=True,min_periods=1).median())).abs()<.015]; C=Clock(s.to_frame()); D=pd.bdate_range('2009-03-20','2025-03-19')
T=[f'{k:02d}:00' for k in range(7,24)]; X=pd.concat({t:C.at('Asia/Shanghai',D,t)[c] for t in T},axis=1)
for k in range(0,6): X[f'{24+k}:00']=C.at('Asia/Shanghai',D,f'{k:02d}:00',1)[c]
X['31:00']=X['07:00'].shift(-1); f=lambda v:'%+5.1f/%+4.1f'%st(v)[:2]
P=[(2009,2012),(2013,2017),(2018,2021),(2022,2025)]; print('missing by year',X.isna().mean(axis=1).groupby(D.year).mean().round(2).to_dict())
k=list(X)
for a,b in zip(k[:-1],k[1:]): v=X[b]-X[a]; print(a,b,f(v),'|',' '.join(f(v[(D.year>=p)&(D.year<=q)]) for p,q in P))
for a,b in (('07:00','15:00'),('08:00','12:00'),('09:00','11:00'),('15:00','23:00'),('23:00','31:00'),('07:00','31:00')): v=X[b]-X[a]; print('block',a,b,f(v),'|',' '.join(f(v[(D.year>=p)&(D.year<=q)]) for p,q in P),'sharpe %.2f'%(v.mean()/v.std()*252**.5))

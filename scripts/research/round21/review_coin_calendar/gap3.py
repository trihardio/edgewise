# runs the lab's own functions read-only to see which settings and trades make the 2025 gap
import sys; sys.path.insert(0,'scripts/research/round21/coin_calendar')
import swap4 as Z, pandas as pd, numpy as np
from cc import *
a=Z.ev(pd.read_parquet(D/'reopen_raw.parquet').query("src!='bitget'")); print(len(a))
A=Z.mat(a); a0=np.flatnonzero(YR==2020)[0]+60; r,pk=roll(A,2022,5,a0); print(st(r),yrs(r,YR[YR>=2022])); print({y:[Z.G[i] for i in p] for y,p in pk.items() if y>2024})
for g in(('any',168,'majors','eq'),('any',168,'majors','vol')): print(g,yrs(A[Z.G.index(g)],YR))
T=[];Z.bk(a,168,'majors','eq',T=T); T=pd.DataFrame(T,columns=['h','net','i']); T['c']=C.symbol.values[T.i]; T['t']=[str(T0+pd.Timedelta(hours=h))[:13] for h in T.h]; T[T.t.str[:4]=='2025'].to_csv('scripts/research/round21/review_coin_calendar/lab2025.csv',index=False); print(T[T.t.str[:4]=='2025'].net.describe().round(3).to_dict())

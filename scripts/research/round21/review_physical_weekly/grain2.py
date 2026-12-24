"""Why my grain book is 0.47 and the lab's 0.62: change one construction choice at a time, then many at once."""
import core as K
from core import *
import itertools
B=Fut(); s=lambda y:round(float(y.mean()/y.std()*ANN),2); lab=pd.read_csv(H.parent/"physical_weekly/returns_grain_flow.csv",parse_dates=["date"]).set_index("date").ret
seas0=K.seas; daily0=K.daily; vol0=B.vol.copy()
def seasL(x):
    n=pd.concat([x.shift(round(52.18*y)+d) for y in range(1,6) for d in range(-2,3)],axis=0,keys=range(25)); m=n.groupby(level=1); return m.mean().where(m.count()>=15)
def dailyL(x,rel,days,norm=750):
    y=x.copy(); y.index=pd.DatetimeIndex(rel); y=y[~y.index.duplicated(keep="last")].sort_index(); y=y.reindex(days.union(y.index)).ffill(limit=30).reindex(days)
    return (y/y.abs().rolling(750,min_periods=200).mean().shift(1)).clip(-2,2)
def book(vol="mine",sea="mine",day="mine",lead=0,share=1/3,sg=False):
    K.seas=seasL if sea=="lab" else seas0; K.daily=dailyL if day=="lab" else daily0; B.vol=B.r.ewm(halflife=30,min_periods=40).std()*ANN if vol=="lab" else vol0
    V=K.versions(dayset=B.days); W={k:B.weight(v) for k,v in V.items()}; P2=pd.DataFrame({k:B.pnl(w,2) for k,w in W.items()}); w,_=rolling(W,P2,1995,share=share); q=lever(w,B.pnl); y=B.pnl(q)["1995":]; return y,B.pnl(q,2)["1995":]
for a in (dict(),dict(vol="lab"),dict(sea="lab"),dict(day="lab"),dict(vol="lab",sea="lab",day="lab"),dict(vol="lab",sea="lab",day="lab",share=1.)):
    y,y2=book(**a); j=pd.concat([y,lab],axis=1).dropna(); print(a or "as frozen",st(y)[0],"2x",s(y2),"corr",round(j.corr().iloc[0,1],3),flush=True)

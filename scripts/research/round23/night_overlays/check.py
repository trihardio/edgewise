"""Trades of the overlay: share won, average hedged trade, names the desk holds at the same time, best trades taken out."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np, pandas as pd
O=Path(__file__).resolve().parent; P=O.parents[1]/"round22/review_refill"; sys.path.insert(0,str(P))
src=(P/"overlooked.py").read_text(encoding="utf-8").split("r, v = account(")[0]; g={"__name__":"x","__file__":str(P/"overlooked.py")}; LOG=[]; g["LOG"]=LOG
b="                cash += x * (1 - COST[i])\n"; assert src.count(b)==1; src=src.replace(b,b+"                LOG.append((key[0], key[1], i, a, d, x * (1 - COST[i]) / v0 * (1 - COST[i]) - 1, v0 / eq))\n"); exec(compile(src,"ov","exec"),g)
z=np.load(O/"data/careful.npz"); t=g["t"]; dv=np.nan_to_num(t.dv20.to_numpy()); HS=t.s.to_numpy(); big=(.0246*1e5*.372/3>.25*.069*dv)|(dv<=0); g["COST"]=np.where(big,HS,.25*HS)+.0005; g["account"](g["ch"]|{2015:g["ch"][2016]},g["S0"])
L=pd.DataFrame(LOG,columns="v j i a d r w".split()); yr=g["yr"]; L=L[yr[L.a]>=2016]; from run5 import lib
I=np.cumprod(1+lib.IWM); L["h"]=L.r-(I[L.d]/I[L.a]-1); q=L.groupby(["j","a"]).agg(r=("r","mean"),h=("h","mean"),w=("w","sum"),d=("d","max")).reset_index()
print(f"{len(q)} purchases on {q.a.nunique()} days: won {100*(q.r>0).mean():.0f}%, beat IWM {100*(q.h>0).mean():.0f}%, average {100*q.r.mean():+.1f}%, over IWM {100*q.h.mean():+.1f}% (middle {100*q.h.median():+.1f}%), t by month", end=" ")
mo=pd.Series(q.h.values).groupby(pd.DatetimeIndex(g["DAYS"][q.a]).to_period("M")).mean(); print(round(mo.mean()/mo.std()*len(mo)**.5,1)); c=(q.h*q.w).sort_values(ascending=False); print("profit without the best 10 and 30 purchases:",[round(100*(c.sum()-c[:k].sum())/c.sum()) for k in (10,30)],"%; sum by year over IWM, points of the book",[round(100*float((q.h*q.w)[yr[q.a]==y].sum()),1) for y in range(2016,2027)])
e=pd.read_parquet(O.parent/"review_us_desk/data/evt.parquet",columns=["j","e0","fd","g"]); e=e[e.fd]; k={}
for j,s in zip(e.j,e.e0): k.setdefault(int(j),[]).append(int(s))
ov=[any(s<=a+5 and s+42>=a for s in k.get(int(j),[])) for j,a in zip(q.j,q.a)]; print("the desk could hold the same company:",round(100*np.mean(ov)),"% of purchases")

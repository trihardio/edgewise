"""Lab code against my rebuild, piece by piece (imports the lab's modules read-only)."""
import sys; sys.dont_write_bytecode=True
from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/"nq_day"))
import numpy as np, pandas as pd
import system as S
from rebuild import pieces, stats, panel, weights
from attack2 import book
R1,R2=S.table(["NQ","ES"],1.),S.table(["NQ","ES"],2.)
for l,Rc in (("lab 1x",None),("lab 2x cost, weights at 1x",R2)):
    r,w=S.chain(R1,Rc=Rc); s=stats(r); q=stats(r["2023":]); print(l,s["cagr"],s["sharpe"],s["dd"],"| 23-26",q["cagr"],q["sharpe"])
r,w=S.chain(R2); s=stats(r); print("lab 2x, weights at 2x",s["cagr"],s["sharpe"])
mine1,mine2=panel(),panel(cost=2)
P=[c for c in mine1 if "band_all" not in c]; W=weights(mine1[P],range(2020,2027)); Y=mine2[mine2.index.year>=2020][P]; r=(Y*W.loc[Y.index.year].set_index(Y.index)).sum(axis=1); s=stats(r); q=stats(r["2023":]); print("mine 2x cost, weights at 1x",s["cagr"],s["sharpe"],s["dd"],"| 23-26",q["cagr"],q["sharpe"])
for m in ("NQ","ES"):
    for k in ("band","fade","night","orb"):
        a=R1[f"{m}.{k}"]; b=mine1[f"{k}_{m}"].reindex(a.index).fillna(0); a2=R2[f"{m}.{k}"]; b2=mine2[f"{k}_{m}"].reindex(a.index).fillna(0)
        d=(a-b).abs().sort_values(ascending=False)
        print(m,k,"corr",round(a.corr(b),3),"bp/day lab %.2f mine %.2f"%(a.mean()*1e4,b.mean()*1e4),"cost bp lab %.2f mine %.2f"%((a-a2).mean()*1e4,(b-b2).mean()*1e4),"largest gaps",[(str(i.date()),round(a[i]*100,2),round(b[i]*100,2)) for i in d.index[:3]])

"""Rolling chain 2020-2026 of the frozen pieces, luck checks, and the shape of the result."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D, stats, by_year
from nb import P, sh
from system import table, chain, pieces
import os
W=csv.writer(open("trials.csv","a",newline=""))
f=D/"streams.pkl"
if f.exists(): R,R2=pd.read_pickle(f)
else:
    R=table(["NQ","ES","RTY","DOW"]); R2=table(["NQ","ES","RTY","DOW"],2.0); pd.to_pickle((R,R2),f)
R,R2=R[:"2026-12-11"],R2[:"2026-12-11"]
def rep(n,r):
    s=stats(r); print(f"{n:26s} cagr {s['cagr']:5.1f} sh {s['sharpe']:5.2f} vol {s['vol']:4.1f} dd {s['dd']:6.1f} hit {s['green']:.0f}% n{s['days']} worst {s['worst']} | {by_year(r)}")
sets={"NQ day (band+fade)":["NQ.band","NQ.fade"],"NQ night":["NQ.night"],"NQ all":["NQ.band","NQ.fade","NQ.orb","NQ.night"],"NQ no orb":["NQ.band","NQ.fade","NQ.night"],
 "NQ+ES no orb":[f"{m}.{k}" for m in ("NQ","ES") for k in ("band","fade","night")],"NQ+ES all":[f"{m}.{k}" for m in ("NQ","ES") for k in ("band","fade","night","orb")],"four markets, all":None}
for n,u in sets.items():
    r,w=chain(R,use=u); rep(n,r); r2,_=chain(R,use=u,Rc=R2); print(f"{'   2x costs':26s} cagr {stats(r2)['cagr']:5.1f} sh {sh(r2):.2f} | 2023+ sharpe {sh(r['2023':]):.2f}, at 2x {sh(r2['2023':]):.2f}"); W.writerow(["chain",n,"",round(sh(r),3),1])
print(chain(R)[1].T.to_string())

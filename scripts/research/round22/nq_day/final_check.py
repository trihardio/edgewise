"""Figures the report quotes that no other script prints."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D
from nb import P, sh
R,_=pd.read_pickle(D/"streams.pkl"); R=R[:"2026-12-11"]
for t in ("NQ","ES"):
    r=R[f"{t}.plain"]; print(t,"plain",round(sh(r[:"2022"]),2),round(sh(r["2023":]),2))
    p=P(G(t,None,"2026-12-12")); z=pd.Series(np.r_[np.nan,(p.x[:,-1]/p.Cp-1)[:-1]]/p.sig[:,-1],p.days); a=r[(z<-2)]
    print("  after z<-2 bp a day",round(a[:"2022"].mean()*1e4,1),len(a[:"2022"]),round(a["2023":].mean()*1e4,1),len(a["2023":]))
print(pd.read_csv("trials.csv").groupby("part").n.sum().to_dict())

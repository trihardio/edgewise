from sigs import *; import t2
from t1 import both,L,btc,alt
D=t2.D; t=table(D); T,M=rule(D,t); T0,M0=t2.T_((3,45),t2.DI["hh5"],t2.EX["v0"]); print("main",len(T),T.R.mean(),"panel version",len(T0),T0.R.mean())
t2.show("main",book(T,M,.01,.1,1.,both,1.5,end="2026-11-30"))
import os
for w in ("byb","v"):
    if not os.path.exists(HERE/f"data/h1_{w}.npy"): continue
    D2=Data(f"h1_{w}.npy",f"h1_{w}_meta.csv"); q=table(D2); T,M=rule(D2,q); T["y"]=T.t.dt.year
    if w=="v": T["ven"]=T.key.str.split(":").str[0]; print(T.groupby("ven").R.agg(["size","mean"]).T.round(2).to_string())
    print(w,len(T),"R %.3f win %.1f"%(T.R.mean(),(T.R>0).mean()*100),"R 2x %.3f"%rule(D2,q,k=2.)[0].R.mean(),T.groupby("y").R.agg(["size","mean"]).round(2).T.to_string())
    t2.show(w,book(T,M,.01,.1,1.,both,1.5,end="2026-11-30")); t2.show(w+" unhedged",book(T,M,.01,.1,1.,end="2026-11-30"))

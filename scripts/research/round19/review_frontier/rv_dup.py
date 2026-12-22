# HLP lab file check: recompute from raw and compare
import json,numpy as np,pandas as pd
d=dict(json.load(open("../frontier/data/hlp.json"))["portfolio"]); r=pd.read_csv("../frontier/returns_hlp_vault.csv").ret.to_numpy()
a=np.array(d["allTime"]["accountValueHistory"],float); p=np.array(d["allTime"]["pnlHistory"],float); dp=np.diff(p[:,1]); e0=a[:-1,1]; e1=np.maximum(a[1:,1]-dp,0)
m=np.where(dp>0,dp/np.maximum(np.maximum(e0,e1),1e3),dp/np.maximum((e0+e1)/2,1e3)); print("max gap to lab file",np.abs(m-r).max(), len(r))
q=np.array(d["month"]["pnlHistory"],float); v=np.array(d["month"]["accountValueHistory"],float); u=np.diff(q[:,1])/v[:-1,1]; c=np.cumprod(1+u); print("last month",round((c[-1]-1)*100,2),"% dd",round((1-c/np.maximum.accumulate(c)).max()*100,2),"% at about 15h steps")
w=pd.Series(m[1:],pd.to_datetime(a[2:,0],unit="ms"))["2025":]; print("2025+ median step %",round(w.median()*100,3),"annual at median",round(((1+w.median())**(365.25/13.4)-1)*100,1))

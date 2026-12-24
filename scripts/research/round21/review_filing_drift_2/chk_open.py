"""Opening prices by year: are they there, stale, wild?"""
import numpy as np
D="../../round19/us_factory/data"; z=np.load(D+"/meta.npz"); days=z["days"]; yr=days.astype("datetime64[Y]").astype(int)+1970; SRC=z["SRC"]
P,O,DV=(np.load(f"{D}/{k}.npy",mmap_mode="r") for k in ("P","O","DV"))
print("year: closes, share with an open, same for Yahoo names, open=close share, open 30% from close, zero volume share")
for Y in range(2014,2027):
    a,b=np.searchsorted(yr,Y),np.searchsorted(yr,Y,side="right"); p=np.isfinite(P[a:b]); o=np.array(O[a:b]); f=np.isfinite(o)&(o>0); d=np.array(DV[a:b])
    print(Y,p.sum(),round(f.sum()/p.sum(),3),round(f[:,SRC==1].sum()/p[:,SRC==1].sum(),3),round((o[f]==1).mean(),3),round((np.abs(o[f]-1)>.3).mean(),5),round((d[f]==0).mean(),4))

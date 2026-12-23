"""Are the opens real? Where do the big jumps sit?"""
import numpy as np, pandas as pd
z=np.load("data/panel.npz"); C,O,H,L,R,V,pv,src=(z[k] for k in ("C","O","H","L","R","val","prev","src")); d=pd.DatetimeIndex(z["days"]); nm=z["names"]
Cf=pd.DataFrame(C).ffill().to_numpy(); lr=np.diff(np.log(Cf),axis=0); i,j=np.where(abs(lr)>.45); e=pd.DataFrame(dict(day=d[i+1],n=nm[j],lr=lr[i,j].round(2)))
for y in (2018,2024): print(e[e.day.dt.year==y].groupby("day").size().to_string())
print(e[(e.day.dt.year==2024)].head(8).to_string())
k=e[(e.day.dt.year==2024)].iloc[0]; jj=list(nm).index(k.n); t=d.get_loc(k.day); print(pd.DataFrame(dict(day=d[t-3:t+4],R=R[t-3:t+4,jj],C=C[t-3:t+4,jj],prev=pv[t-3:t+4,jj],V=V[t-3:t+4,jj])).to_string())
v20=pd.DataFrame(V).rolling(20).mean().to_numpy(); P=np.vstack([np.full((1,C.shape[1]),np.nan),Cf[:-1]]); liq=(v20>1e9)&np.isfinite(C)&(H>L)
rows=[]
for y in range(2009,2027):
    m=liq&(d.year==y)[:,None]
    rows.append((y,m.sum()/(d.year==y).sum(),(abs(O/C-1)[m]<1e-5).mean(),(abs(O/P-1)[m]<1e-5).mean(),(abs(C/P-1)[m]<1e-5).mean(),np.nanmean((O/P-1)[m])*1e4,np.nanmean((C/O-1)[m])*1e4))
print(pd.DataFrame(rows,columns=["y","liq","o=c","o=prevc","c=prevc","gap_bp","intra_bp"]).round(3).to_string())

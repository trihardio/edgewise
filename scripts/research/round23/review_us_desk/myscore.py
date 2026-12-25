"""My own day score s: trees and ridge on opening-to-close over IWM, refitted each January on earlier years only. Then s, z ranks. Written before opening the lab's code. -> data/sc.npz"""
import sys,numpy as np,pandas as pd,warnings,time; from pathlib import Path
warnings.simplefilter("ignore"); H=Path(__file__).resolve().parent; R=H.parents[1]; W=R/"round22/review_us_dead/data"; sys.path.insert(0,str(R/"round20/us_fundamentals")); sys.dont_write_bytecode=True; import gbm
days=np.load(R/"round19/us_factory/data/meta.npz")["days"]; T=len(days); yr=days.astype("datetime64[Y]").astype(int)+1970
e=pd.read_parquet(W/"E_new.parquet",columns=["a","e0","eo","row"]); X=np.load(W/"X_new.npy",mmap_mode="r"); nm=np.load(W/"names.npy").tolist(); keep=[i for i,n in enumerate(nm) if n not in ("m_turn","m_r1")]
iwo=np.load(R/"round21/review_filing_drift_2/data/ev.npz")["iwo"]; i=e.e0.values; a=e.a.values
y=1/e.eo.values-1/iwo[np.maximum(i,0)]; y=np.where(i>0,y,np.nan); q=a//63; f=np.isfinite(y); s=pd.Series(y)
lo,hi=s.groupby(q).transform(lambda v:v.quantile(.01)).values,s.groupby(q).transform(lambda v:v.quantile(.99)).values; t=np.clip(y,lo,hi); t=(t-pd.Series(t).groupby(q).transform("mean").values)/pd.Series(t).groupby(q).transform("std").values
sess=np.minimum(a+1,T-1); Y=yr[sess]; tree,lin=np.full(len(e),np.nan),np.full(len(e),np.nan); t0=time.time()
for yy in range(2014,2027):
    te=np.flatnonzero(Y==yy); tr=np.flatnonzero(f&(i<np.searchsorted(yr,yy))&(Y<yy)); B,E=gbm.bins(np.asarray(X[tr])[:,keep]); b=gbm.bins(np.asarray(X[te])[:,keep],E)[0]
    tree[te]=np.mean([gbm.predict(b,gbm.fit(B,t[tr].astype("f4"),ntree=200,depth=4,lr=.04,seed=k)) for k in (11,12,13)],0)
    z=lambda b_:np.where(b_>0,(b_.astype("f4")-16)/9.2,0).T; G=np.eye(len(keep))*2000.; v=np.zeros(len(keep))
    for c in range(0,len(tr),30000): A=z(B[:,c:c+30000]); G+=A.T@A; v+=A.T@t[tr[c:c+30000]]
    lin[te]=z(b)@np.linalg.solve(G,v); print(yy,len(tr),len(te),round(time.time()-t0),flush=True)
def rank250(p):
    """share of the scores of the 250 sessions before this evening that lie below"""
    o=np.full(len(p),np.nan); k=np.flatnonzero(np.isfinite(p)); k=k[np.argsort(a[k],kind="stable")]; A,P=a[k],p[k]
    for x in np.unique(A):
        l,m,r=np.searchsorted(A,[x-250,x,x+1]); 
        if m-l>800: o[k[m:r]]=np.searchsorted(np.sort(P[l:m]),P[m:r])/(m-l)
    return o
S=rank250(rank250(tree)+rank250(lin)); g=np.load(W/"grand9_new_drop.npy").astype("f8"); Z=rank250(S+g); np.savez(H/"data/sc.npz",s=S,z=Z,g=g,y=y)
for n,v in dict(s=S,z=Z,g=g).items(): m=np.isfinite(v)&f&(Y>=2016); print(n,"rank ic",round(pd.Series(v[m]).corr(pd.Series(y[m]),method="spearman"),4),"top 5%",round(100*np.nanmean(y[m&(v>.95)]),3))

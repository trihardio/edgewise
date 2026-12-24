"""Round 19's US price table on the repaired basis -> data/RX.npy (float32, T x N).
RX is the daily total return on a day with a REAL print (price printed, and for a Yahoo row some volume traded); empty otherwise.
Before the first and after the last print it is empty as well. A name that ends without a sign of a deal loses half the day after its last print (as in rounds 19 to 21).
Jumps that cannot be real are cut: SEC-only names up more than 6-fold in one print step without a second print near the new level.
The return of a day after a gap covers the whole gap (R already does that). Report by year goes to stdout."""
import numpy as np, pandas as pd
from pathlib import Path
O19=Path(__file__).resolve().parents[2]/"round19/us_factory/data"; D=Path(__file__).resolve().parent/"data"
z=np.load(O19/"meta.npz",allow_pickle=True); days,LAST,SRC,END=(z[k] for k in ("days","LAST","SRC","END")); T,N=len(days),len(LAST); yr=days.astype("datetime64[Y]").astype(int)+1970
if __name__=="__main__":
    R,P,DV,MC=(np.load(O19/f"{k}.npy",mmap_mode="r") for k in ("R","P","DV","MC")); out=np.lib.format.open_memmap(D/"RX.tmp.npy","w+","f4",(T,N)); ys=np.arange(2010,2027); C={k:np.zeros(len(ys),int) for k in "prints noprint_R0 stale_novol jump_cut wild".split()}; first=np.zeros(N,int); ex=[]
    for s in range(0,N,800):
        c=slice(s,min(s+800,N)); r,p,v=np.array(R[:,c],"f8"),np.array(P[:,c]),np.array(DV[:,c]); src=SRC[c]; has=np.isfinite(p); i=np.arange(T)[:,None]
        f=np.where(has.any(0),has.argmax(0),T); first[c]=f; alive=(i>=f)&(i<=LAST[c]); gap=alive&~has; stale=has&(src==1)&~(v>0); last_=LAST[c]
        x=np.where(has,r,np.nan)
        cut=np.zeros_like(has)
        for t,q in np.argwhere(has&(x>5)&alive):
            nx=p[t+1:t+12,q]; nx=nx[np.isfinite(nx)]; pv=p[max(0,t-12):t,q]; pv=pv[np.isfinite(pv)]; ok=len(nx)>1 and np.median(nx)>.5*p[t,q] and len(pv)>1 and np.median(pv)<.5*p[t,q]; ex.append((days[t],int(s+q),int(src[q]),float(x[t,q]),bool(ok)))
            if not ok or x[t,q]>9: cut[t,q]=True
        x[cut]=0; x[stale]=np.nan
        for q in np.flatnonzero((END[c]==2)&(last_<T-1)): x[last_[q]+1,q]=-.5
        out[:,c]=x
        for n,y in enumerate(ys): m=yr==y; C["prints"][n]+=has[m].sum(); C["noprint_R0"][n]+=gap[m].sum(); C["stale_novol"][n]+=stale[m].sum(); C["jump_cut"][n]+=cut[m].sum(); C["wild"][n]+=(np.abs(np.nan_to_num(x[m]))>1).sum()
    out.flush(); (D/"RX.tmp.npy").rename(D/"RX.npy"); np.save(D/"first.npy",first); print(pd.DataFrame(C,index=ys).to_string()); print("jumps over 6-fold",len(ex),"kept",sum(e[4] for e in ex)); print(pd.DataFrame(ex,columns="d col yahoo r ok".split()).sort_values("r").tail(12).to_string())

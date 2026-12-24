"""Filing Drift at the first auction, the paper book's own event table (round 21 review: repaired, autumn 2026 in), in the lab's simulator."""
from us import *
def load(fill="qo"):
    z=np.load(RR/"round21/review_filing_drift_2/data/attack.npz"); L={k[2:]:z[k] for k in z.files if k.startswith("L_")}; g=z["G"]; j=L["j"].astype(int); s=L["a"].astype(int)+1
    P=arr("P"); i=np.full(len(s),-1); eo=np.full(len(s),np.nan)
    for b in range(3,-1,-1):
        t=np.minimum(s+b,T-1); ok=np.isfinite(RX[t,j])&np.isfinite(P[t,j])&(s+b<T); i=np.where(ok,t,i); eo=np.where(ok,np.where((b==0)&L["opn"]&(fill=="qo"),1/np.maximum(L["g0"],1e-9),np.nan),eo)
    hs=L["hs"].astype("f8"); L.update(g=g,i=i,eo=eo,hs=hs,ok=(L["px"]>=2)&(hs<.015)&(i>=0)&np.isfinite(g),dv=z["dv"]); return L,z
def grid(B,L,keep=None,w=None,cost=1.,idle=TB,score=None,ver=VER):
    M,I=np.zeros((len(ver),T)),np.zeros((len(ver),T)); base=L["ok"] if keep is None else L["ok"]&keep; g=L["g"] if score is None else score
    for q,(b,c,H,n) in enumerate(ver): lo,hi=BANDS[b]; k=np.flatnonzero(base&(L["mc"]>=lo)&(L["mc"]<hi)&(g>c)); M[q],I[q]=B.run(k,H,n,w=w,cost=cost,idle=idle,score=score)
    return M,I
def book(L): return Book(L["j"].astype(int),np.maximum(L["i"],0),L["eo"],L["hs"]+.0005,L["g"])
if __name__=="__main__":
    import time; L,z=load(); t=time.time(); B=book(L); print("load",time.time()-t,B.R.shape); t=time.time(); M,I=grid(B,L); print("54 versions",time.time()-t); r,v=chain(M,pick(M),I); show("first auction, repaired",r); show("review's file",z["r"]); print("corr",np.corrcoef(r[yr>=2016],z["r"][yr>=2016])[0,1],"invested",v[yr>=2016].mean()); np.savez(D/"fd_base.npz",M=M,I=I,r=r,v=v)

"""The other end of the same score, bought back into the book: short the worst filings (borrow at the fee model calibrated on IBKR's list, fee3.npy) in place of part of the IWM short.
trades | (default) books"""
import sys
from us import *
import fd; from hedge import hedge, full, FEE, weights
own=np.load(D/"rel_age.npy"); L,_=fd.load(); stale=np.nan_to_num(own,nan=-1)>=3; j,i=L["j"].astype(int),np.maximum(L["i"],0); FE=np.load(RR/"round20/us_text/data/fee3.npy",mmap_mode="r"); fee=np.array([FE[max(a-1,0),q] for a,q in zip(i,j)],"f8"); y=yr[i]
u=RR/"round21/vetoes/data/us_flags.parquet"
def shorts(B,k,H,n,feecap=.1,cost=1.,start="2014-01-01",cap=2.,feex=1.):
    """1/n of equity short a name, sized at the entry, drifting with its price, cut back to the first size when it has doubled; the proceeds earn nothing. Return per unit of the whole account, share short"""
    out,sh=np.zeros(T),np.zeros(T); pos={}; by={}; s0=sess(start); tr=[]
    for e in k[np.lexsort((L["g"][k],i[k]))]:
        if fee[e]*feex<feecap: by.setdefault(int(i[e]),[]).append(e)
    for t in range(s0,T):
        r=0.; new=by.get(t,[])
        for q in list(pos):
            p=pos[q]; g=B.R[t,q]; r+=-p[0]*g-p[0]*p[3]*feex/252; p[4]+=-p[0]*g-p[0]*p[3]*feex/252; p[0]*=1+g
            if p[0]>cap*p[1]: c=(p[0]-p[1])*p[2]*cost; r-=c; p[4]-=c; p[0]=p[1]
            if t>=p[5] or t>LAST[B.J[q]]: c=p[0]*p[2]*cost; r-=c; tr.append((p[6],(p[4]-c)*n)); del pos[q]
        for e in new:
            q=B.c[e]
            if q in pos or len(pos)>=n or t>=LAST[j[e]]: continue
            w=1/n; hc=L["hs"][e]+.0005; r-=w*hc*cost; v=w; x0=-w*hc*cost
            if np.isfinite(L["eo"][e]): g=1/L["eo"][e]-1; r+=-w*g; x0+=-w*g; v=w*(1+g)
            pos[q]=[v,w,hc,fee[e],x0,t+H,e]
        out[t]=r; sh[t]=sum(p[0] for p in pos.values())
    return out,sh,tr
if __name__=="__main__":
    B=fd.book(L); base=L["ok"]&(L["px"]>=3)&np.isfinite(fee)&(y>=2014)
    if "trades" in sys.argv:
        nt=pd.read_parquet(u); nt=nt[nt.kind=="nt"]; key=np.sort(nt.j.values.astype("i8")*10000+nt.k.values); q=j.astype("i8")*10000+i; a=np.maximum(np.searchsorted(key,q,"right")-1,0); late=(key[a]//10000==j)&(q-key[a]<=126)
        for H in (10,21,42,63):
            F=B.fwd(H)
            for bn,(lo,hi) in BANDS.items():
                o=[]
                for c in (.01,.02,.05):
                    for fc in (.03,.1,1.):
                        k=base&(L["mc"]>=lo)&(L["mc"]<hi)&(L["g"]<c)&(fee<fc)&np.isfinite(F); net=-F[k]-fee[k]*H/252-2*(L["hs"][k]+.0005); o.append(f"<{c} fee<{fc}: n{k.sum()} {100*-F[k].mean():+.1f} net {100*net.mean():+.1f} t{net.mean()/net.std()*k.sum()**.5:+.1f}")
                print(H,bn," | ".join(o),flush=True)
        F=B.fwd(21)
        for nm,m in (("stale",stale),("fresh",~stale),("late notice",late)): k=base&(L["mc"]<2e9)&(L["mc"]>=5e7)&(L["g"]<.05)&(fee<.1)&m&np.isfinite(F); net=-F[k]-fee[k]*21/252-2*(L["hs"][k]+.0005); print("worst 5%, fee<10%,",nm,k.sum(),f"net {100*net.mean():+.1f} t{net.mean()/net.std()*k.sum()**.5:+.1f} by year",{int(v):round(100*net[y[k]==v].mean(),1) for v in np.unique(y[k])})

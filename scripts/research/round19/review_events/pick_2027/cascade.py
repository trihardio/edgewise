"""Own rebuild of the cascade rebound. Signal from closed hourly bars, fill at the next hour's open, hourly marks."""
import warnings; warnings.filterwarnings("ignore")
import itertools, sys, numpy as np, pandas as pd
from load import *
S=list(pd.read_csv(D/"syms.csv").s); J={s:j for j,s in enumerate(S)}
op,cl,qv,fu=mm("open"),mm("close"),mm("qv"),mm("fund")
pr=pd.read_parquet(P/"pit_rank.parquet"); pr=pr[pr.exchange=="binance"]
MEM={}
for m,g in pr.groupby("month"):
    r=g["rank"].to_numpy(); j=np.array([J.get(s,-1) for s in g.symbol]); ok=j>=0
    MEM[m]=(j[ok],r[ok])
mon=T.to_period("M") if T.tz is None else pd.PeriodIndex(T.tz_localize(None),freq="M"); keys=sorted(MEM); KP={k.tz_localize(None).to_period("M"):k for k in keys}
def members(i,a,b):
    k=KP.get(mon[i]);
    if k is None: return np.array([],int)
    j,r=MEM[k]; return j[(r>=a)&(r<=b)]
f=D/"bask.npy"
if f.exists(): B=np.load(f)
else:                                             # mean hourly return of ranks 1-40, 41-100
    B=np.full((len(T),2),np.nan)
    for k in KP:
        ix=np.where(mon==k)[0]; 
        if not len(ix) or ix[0]==0: continue
        c=np.asarray(cl[ix[0]-1:ix[-1]+1],float); q=np.asarray(qv[ix],float)
        for n,(a,b) in enumerate(((1,40),(41,100))):
            j=members(ix[0],a,b); 
            if len(j)<5: continue
            r=c[1:,j]/c[:-1,j]-1; r[~(q[:,j]>0)]=np.nan
            with np.errstate(all="ignore"): B[ix,n]=np.nanmean(r,axis=1)
    np.save(f,B)
SIG={"mix":.4*np.nan_to_num(B[:,0])+.6*np.nan_to_num(B[:,1]),"top":np.nan_to_num(B[:,0]),"mid":np.nan_to_num(B[:,1])}
BUY={"41-100":(41,100),"1-40":(1,40),"1-100":(1,100)}
def cum(x,L): l=np.concatenate([[0],np.cumsum(np.log1p(x))]); o=np.full(len(x),np.nan); o[L-1:]=np.exp(l[L:]-l[:-L])-1; return o
def path(t,buy,H,delay=1,cost=.003):              # entry open[t+delay]; hourly equity path of an equal-dollar basket
    e=t+delay; x=min(e+H,len(T)-1); j=members(e,*BUY[buy]); p0=np.asarray(op[e,j],float); ok=np.isfinite(p0)&(np.asarray(qv[t,j])>0); j=j[ok]; p0=p0[ok]
    c=pd.DataFrame(np.asarray(cl[e:x,j],float)).ffill().to_numpy(); o=np.asarray(op[x,j],float); last=np.where(np.isfinite(o),o,c[-1])
    g=np.cumsum(np.asarray(fu[e+1:x+1,j],float)*c/p0,axis=0) if H else 0    # long pays positive funding settled after entry
    v=c/p0-g; v[-1]=last/p0-g[-1]
    q=v.mean(1)-1-cost/2; q[-1]-=cost/2; return e,x,q,len(j)
def trades(sig,buy,L,d,H,**k):
    z=cum(SIG[sig],L); hit=np.where(z<=d)[0]; out=[]; free=0
    for t in hit:
        if t<free or t+2>=len(T) or mon[t]<pd.Period("2020-04"): continue
        e,x,q,n=path(t,buy,H,**k); out.append((t,e,x,q,n)); free=x      # next signal may fire at the exit hour
    return out
def daily(tr):
    h=np.zeros(len(T))
    for t,e,x,q,n in tr: h[e:x]+=np.diff(np.concatenate([[0],q]))/np.concatenate([[1],1+q[:-1]])
    return pd.Series(1+h,index=T.tz_localize(None)).resample("D").prod()-1
def st(r):
    e=(1+r).cumprod(); return dict(cagr=round(100*(e.iloc[-1]**(365.25/len(r))-1),1),sh=round(r.mean()/r.std()*365**.5,2) if r.std()>0 else 0,dd=round(100*(e/e.cummax()-1).min(),1))
yr=lambda r:((1+r).groupby(r.index.year).prod()-1).mul(100).round(1).to_dict()
if __name__=="__main__":
    a=trades("mix","41-100",4,-.09,24); r=daily(a)
    print("fixed rule all yrs",st(r),yr(r)); print("2022+",st(r["2022":]))
    for t,e,x,q,n in a: print(T[t].strftime("%Y-%m-%d %H"),n,round(100*q[-1],1),end=" | ")
    print()
    b=daily(trades("top","1-100",4,-.09,24)); c=pd.concat([r["2022"],b["2023"],r["2024":]]); print("lab picks chained",st(c),yr(c))
    c.rename("ret").rename_axis("date").to_csv(D/"cascade_picks.csv")
    for nm,k in (("2x cost",dict(cost=.006)),("cost 1.5%",dict(cost=.015)),("1h late",dict(delay=2)),("3h late",dict(delay=4)),("6h late",dict(delay=7))):
        q=daily(trades("mix","41-100",4,-.09,24,**k))["2022":]; print(nm,st(q),yr(q))
    print("neighbours 2022+:"); 
    for L,d in ((2,-.07),(4,-.07),(4,-.08),(4,-.10),(4,-.11),(4,-.12),(6,-.10),(3,-.09)):
        for H in (12,24,48): q=daily(trades("mix","41-100",L,d,H))["2022":]; print(L,d,H,st(q)["cagr"],st(q)["sh"],end=" | ")
    # own rolling choice
    G=list(itertools.product(SIG,BUY,((1,-.05),(1,-.07),(4,-.07),(4,-.09),(4,-.12),(12,-.10),(12,-.14),(24,-.12),(24,-.18)),(12,24,48,96)))
    R={g:daily(trades(g[0],g[1],g[2][0],g[2][1],g[3])) for g in G}; ch=[]
    print("\nown rolling over",len(G))
    for y in range(2022,2027):
        s={g:(x[:str(y-1)].mean()/x[:str(y-1)].std() if x[:str(y-1)].std()>0 else -9) for g,x in R.items()}; g=max(s,key=s.get); ch.append(R[g][str(y)]); print(y,g,round(100*((1+ch[-1]).prod()-1),1))
    c=pd.concat(ch); print(st(c),yr(c)); c.rename("ret").rename_axis("date").to_csv(D/"cascade_ownroll.csv")

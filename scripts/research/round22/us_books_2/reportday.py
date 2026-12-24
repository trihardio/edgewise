"""'Report Day': fresh quarterly reports filed since the last close; at the opening auction buy the best scores and short the worst, sell all at the same close. Flat overnight, bills on the account. January choice among all versions, twins, luck, costs, late fill."""
import sys
from us import *
import fd
L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); I=np.maximum(L["i"],0); j=L["j"].astype(int); g=L["g"]; op=np.isfinite(L["eo"]); r1=np.where(op,1/L["eo"]-1,np.nan); bad=op&((r1<-.8)|(r1>2)); r1=np.where(bad,np.nan,r1); hs=L["hs"]; ok=(L["px"]>=2)&(L["i"]>=0)&np.isfinite(g)&np.isfinite(r1)&(hs<.015); print("events at an opening",ok.sum(),"thrown out as impossible days",bad.sum()); gapn=np.array([RX[a,b] for a,b in zip(I,j)],"f8"); gap=(1+gapn)*L["eo"]-1
def day(m,sgn,n,score,c,fr=None):
    """equal parts of 1/n of the account, at most n names, best first; cost both ways"""
    k=np.flatnonzero(m); o=k[np.lexsort((-sgn*score[k],I[k]))]; d=I[o]; rk=np.arange(len(o))-np.searchsorted(d,d,"left"); o=o[rk<n]; x=sgn*r1[o]-2*(hs[o]*c+.0005*c)-(0 if fr is None else fr[o]); return np.bincount(I[o],x/n,T),np.bincount(I[o],np.full(len(o),1/n),T),o
SZ={"50-2000":(5e7,2e9),"300+":(3e8,1e14),"50+":(5e7,1e14),"2000+":(2e9,1e14)}; V=[(z,h,lc,sc,n,s,f) for z in SZ for h in (.002,.003,.005) for lc,sc in ((.95,.05),(.97,.03),(.98,.02),(.9,.1)) for n in (5,10,20) for s in ("long","short","both") for f in ("fresh","all")]
def grid(c=1.,score=g,late=None,ver=V):
    M=np.zeros((len(ver),T),"f4"); W=np.zeros((len(ver),T),"f4")
    for q,(z,h,lc,sc,n,s,f) in enumerate(ver):
        a,b=SZ[z]; m=ok&(L["mc"]>=a)&(L["mc"]<b)&(hs<h)&((own<3)|(f=="all")); r=np.zeros(T); w=np.zeros(T)
        if s!="short": x,u,_=day(m&(score>lc),1,n,score,c,late); r+=x; w+=u
        if s!="long": x,u,_=day(m&(score<sc),-1,n,score,c,late); r+=x; w+=u
        M[q]=r+TB; W[q]=w
    return M,W
if __name__=="__main__":
    M,W=grid(); print("versions",len(V)); rows=[]; ye=yr>=2016
    for s in ("long","short","both"):
        k=[q for q,v in enumerate(V) if v[5]==s]; sh=(M[k][:,ye]-TB[ye]).mean(1)/M[k][:,ye].std(1)*252**.5; print(s,"excess Sharpe over versions: median",np.median(sh).round(2),"best",sh.max().round(2),"share above 0:",(sh>0).mean().round(2)); C=pick(M[k]); r,w=chain(M[k],C,W[k]); q=show(f"{s}: best five chosen each January",r); print("     share of the account used on an average day",w[ye].mean().round(3),"days with a trade",(w[ye]>0).mean().round(2),"last choice",[V[k[a]] for a in C[2026]][:3]); M2,_=grid(2.,ver=[V[a] for a in k]); show("     2x costs, same choice",chain(M2,C)); rows.append(["report day",f"rolling {s}",q["cagr"],q["sh"],f"{len(k)} versions"])
        np.savez(D/f"reportday_{s}.npz",r=r,w=w)
    for q in ("fresh","all"): k=[a for a,v in enumerate(V) if v[6]==q and v[5]=="both"]; print(q,"mean excess points a year over versions",(M[k][:,ye]-TB[ye]).mean()*25200)
    trial(rows)

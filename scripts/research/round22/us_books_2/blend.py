"""Two independent rebuilds of the same score (round 20's lab: 12 models, round 21's reviewer: 24 models) averaged into one, then ranked against the filings of the 250 sessions before. -> data/blend.npy (row order of fd.load)"""
from us import *
import fd; from hedge import hedge, full
def rank250(v,t):
    o=np.full(len(v),np.nan); k=np.flatnonzero(np.isfinite(v)); k=k[np.argsort(t[k],kind="stable")]; tt,vv=t[k],v[k]
    for d in np.unique(tt):
        a,b,c=np.searchsorted(tt,d-250),np.searchsorted(tt,d),np.searchsorted(tt,d,side="right"); w=np.sort(vv[a:b])
        if len(w)>500: o[k[b:c]]=(np.searchsorted(w,vv[b:c])+np.searchsorted(w,vv[b:c],side="right"))/2/len(w)
    return o
def other(L):
    p,s,sel=(np.load(RR/f"round21/review_filing_drift_2/data/{f}.npz") for f in ("ev","scores","sel")); u=s["u"]; j,i,g=p["j"][u].astype("i8"),p["e0"][u].astype("i8"),sel["GR"].astype("f8"); m=(i>0)&np.isfinite(g); o=np.argsort(j[m]*10000+i[m]); key=(j[m]*10000+i[m])[o]; g=g[m][o]; q=L["j"].astype("i8")*10000+np.maximum(L["i"],0); out=np.full(len(q),np.nan)
    a=np.searchsorted(key,q)
    for off in (-1,0): k=np.clip(a+off,0,len(key)-1); ok=np.abs(key[k]-q)<=2; out=np.where(ok,g[k],out)
    return out
if __name__=="__main__":
    L,_=fd.load(); B=fd.book(L); own=np.load(D/"rel_age.npy"); fr=~(np.nan_to_num(own,nan=-1)>=3); g2=other(L); k=np.isfinite(g2)&np.isfinite(L["g"]); print("matched",np.isfinite(g2)[L["ok"]&(L["mc"]>=5e7)].mean().round(3),"rank agreement",np.corrcoef(g2[k],L["g"][k])[0,1].round(2),"autumn rows matched",np.isfinite(g2[160810:]).mean().round(2)); rows=[]
    lg=lambda x:np.log(np.clip(x,.001,.999)/(1-np.clip(x,.001,.999))); bl=np.where(k,lg(L["g"])+lg(g2),np.where(np.isfinite(L["g"]),2*lg(L["g"]),np.nan)); bl=rank250(bl,L["a"].astype(int)); np.save(D/"blend.npy",bl); np.save(D/"g2.npy",g2); F=B.fwd(21); y=yr[np.maximum(L["i"],0)]; p=L["ok"]&(L["mc"]>=5e7)&(L["mc"]<3e8)&(y>=2014)&np.isfinite(F)
    for nm,g in (("lab",L["g"]),("reviewer",g2),("blend",bl)): print(nm,"$50-300m: over .97",f"{100*F[p&(g>.97)].mean():+.1f}% n {(p&(g>.97)).sum()}","over .98",f"{100*F[p&(g>.98)].mean():+.1f}% n {(p&(g>.98)).sum()}","both over .97" if nm=="blend" else "",f"{100*F[p&(L['g']>.97)&(g2>.97)].mean():+.1f}% n {(p&(L['g']>.97)&(g2>.97)).sum()}" if nm=="blend" else "")
    R={}
    for nm,g in (("lab",L["g"]),("reviewer's on my rows",g2),("blend",bl)):
        for tag,kp in (("all",None),("fresh",fr)):
            Lx=dict(L); Lx["ok"]=L["ok"]&np.isfinite(g); M,I=fd.grid(B,Lx,kp,score=g); r=chain(M,pick(M)); h=hedge(*full(M,I))[0]; R[nm,tag]=(r,h); q=show(f"{nm}, {tag}",r); show("     hedged",h); rows.append(["blend",f"{nm} {tag}",q["cagr"],q["sh"],""])
            if (nm,tag)!=("lab","all"): print("      v paper:",dl(r,R["lab","all"][0]),"| hedged",dl(h,R["lab","all"][1]),flush=True)
    trial(rows); np.savez(D/"blend_r.npz",**{f"{a}_{b}_{c}".replace(" ","_").replace("'",""):x for (a,b),v in R.items() for c,x in zip("rh",v)})

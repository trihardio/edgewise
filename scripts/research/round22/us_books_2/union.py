"""Fresh news from both papers: the 10-Q when it is the first news, and the results release itself (figures read from its text, round 21 table pr) for companies whose habit is to file the 10-Q days later."""
from us import *
import fd; from hedge import hedge, full
own=np.load(D/"rel_age.npy"); L,_=fd.load(); n0=len(np.load(RR/"round21/filing_drift_2/data/ev_qo.npz")["j"]); st=np.nan_to_num(own,nan=-1)>=3
d=pd.DataFrame({"j":L["j"].astype(int),"a":L["a0"].astype(int),"own":np.nan_to_num(own,nan=0.)}).reset_index().sort_values(["j","a"]); d["hab"]=d.groupby("j").own.transform(lambda x:x.shift(1).rolling(4,min_periods=2).median()); hab=np.full(len(own),np.nan); hab[d["index"].values]=d.hab.values
print("habit of 3+ sessions:",np.nanmean(hab>=3).round(2),"then the next gap is 3+ in",(own[hab>=3]>=3).mean().round(2),"else in",(own[hab<3]>=3).mean().round(2))
e=np.load(RR/"round21/filing_drift_2/data/ev_pr.npz"); g=np.load(RR/"round21/filing_drift_2/data/sc_pr_full.npz")["grand"].astype("f8"); s=e["a"].astype(int)+1; j=e["j"].astype(int); P=arr("P"); i=np.full(len(s),-1); eo=np.full(len(s),np.nan)
for b in range(3,-1,-1):
    t=np.minimum(s+b,T-1); ok=np.isfinite(RX[t,j])&np.isfinite(P[t,j])&(s+b<T); i=np.where(ok,t,i); eo=np.where(ok,np.where((b==0)&e["opn"],1/np.maximum(e["g0"],1e-9),np.nan),eo)
lead=L["a"][:n0].astype(int)-e["a"].astype(int); okp=e["e"]&(e["px"]>=2)&(e["hs"]<.015)&(i>=0)&np.isfinite(g); print("releases read",e["e"].sum(),"with 3+ sessions to the report",(e["e"]&(lead>=3)).sum())
def join(kp,keepL):
    """events: reports kept + releases kp"""
    k=np.flatnonzero(kp); c={a:np.r_[L[a],b[k]] for a,b in dict(j=j,mc=e["mc"],px=e["px"],hs=e["hs"].astype("f8"),i=i,eo=eo,g=g).items()}; c["ok"]=np.r_[L["ok"]&keepL,okp[k]]; return c
def go(tag,c):
    B=fd.book(c); M,I=fd.grid(B,c); r=chain(M,pick(M)); q=show(tag,r); h=hedge(*full(M,I))[0]; show("     hedged",h); return r,h,q
base,hb,_=go("base",L); rows=[]
fr,hf,_=go("fresh reports only",{**L,"ok":L["ok"]&~st})
for tag,kp in {"+ releases, habit 3+":hab[:n0]>=3,"+ releases, habit 2+":hab[:n0]>=2,"+ releases, 3+ before the report (hindsight)":lead>=3,"+ every release read":np.ones(n0,bool)}.items():
    c=join(okp&kp,~st); r,h,q=go("fresh"+tag,c); print("      v fresh:",dl(r,fr),"\n      v base:",dl(r,base)); rows.append(["union",tag,q["cagr"],q["sh"],""]); np.savez(D/f"union_{len(rows)}.npz",r=r,h=h)
    F=fd.book(c).fwd(21); k=np.arange(len(c["g"]))>=len(L["g"]); [print(f"      releases over {v}: {int((k&c['ok']&(c['g']>v)&np.isfinite(F)&(c['mc']<3e8)&(c['mc']>=5e7)).sum())} earn {100*np.nanmean(F[k&c['ok']&(c['g']>v)&(c['mc']<3e8)&(c['mc']>=5e7)]):+.1f}") for v in (.97,.98)]
trial(rows)

"""The two thirds of Filing Drift that sit in bills: index funds by the fund-flow clock (never over 1x), index always, or Leveraged Engine A, held with the free cash of the fresh-only book.
prep: open/close legs of QQQ and SPY from round 19's table -> data/idle_px.npz"""
import sys
from us import *
if "prep" in sys.argv:
    sys.dont_write_bytecode=True; sys.path.insert(0,str(RR/"round19/us_leverage")); import lib; ix=pd.to_datetime(np.load(D/"eng.npz")["d"]); np.savez(D/"idle_px.npz",d=ix.values.astype("datetime64[D]"),ON=lib.ON[["NDX","SPX"]].reindex(ix).fillna(0).values,ID=lib.ID[["NDX","SPX"]].reindex(ix).fillna(0).values,cash=lib.R["cash"].reindex(ix).fillna(0).values); raise SystemExit
import itertools, fd; from hedge import hedge, full
p=np.load(D/"idle_px.npz"); d=p["d"]; ON,ID,cash=p["ON"],p["ID"],p["cash"]; Td=len(d); yd=d.astype("datetime64[Y]").astype(int)+1970; fl=pd.read_parquet(D/"flows.parquet").reindex(pd.to_datetime(d)).values
def runo(W,fee=5e-4): n=np.vstack([0*W[:1],W[:-1]]); o=np.vstack([0*W[:2],W[:-2]]); g1=(o*ON).sum(1)+(1-o.sum(1))*cash; dr=(o*(1+ON))/(1+g1)[:,None]; t=np.abs(n-dr).sum(1); return (1+g1)*(1-fee*t)*(1+(n*ID).sum(1))-1
def zs(x,n,win=500,mn=120): s=pd.Series(x).rolling(n,min_periods=n//2).sum(); return ((s-s.rolling(win,min_periods=mn).mean())/s.rolling(win,min_periods=mn).std()).values
V=list(itertools.product(range(3),(5,10,20,40),(.25,.5,1),((1,1,0),(1,.5,0),(1,0,0),(1,1,.5)),(1,5),(0,1))); Z={(g,n):zs(fl[:,g],n) for g in range(3) for n in(5,10,20,40)}; Wt,M=[],np.zeros((len(V),Td))
for q,(g,n,k,s,sm,a) in enumerate(V):
    x=Z[g,n]; e=np.where(x<-k,s[0],np.where(x>k,s[2],s[1])).astype("f8"); e=np.where(np.isfinite(x),e,0.); e=pd.Series(e).rolling(sm,min_periods=1).mean().values if sm>1 else e; w=np.zeros((Td,2)); w[:,a]=e; Wt.append(w); M[q]=runo(w)
W=np.zeros((Td,2))
for Y in range(2011,2027): m=(yd>=2008)&(yd<Y); s=(M[:,m]-cash[m]).mean(1)/M[:,m].std(1); c=np.argsort(-s)[:len(V)//10]; W[yd==Y]=np.mean([Wt[q][yd==Y] for q in c],0)
on=lambda r: pd.Series(r,pd.to_datetime(d)).reindex(pd.to_datetime(days)).fillna(0).values; clock=on(runo(W)); ex=on(W.sum(1)); half=on(runo(np.full((Td,2),.5))); eng=on(np.load(D/"eng.npz")["r"]); show("clock alone, up to 1x",clock); show("half QQQ half SPY",half); show("Engine A",eng); print("clock held on average",ex[yr>=2016].mean().round(2))
L,_=fd.load(); B=fd.book(L); own=np.load(D/"rel_age.npy"); fr=~(np.nan_to_num(own,nan=-1)>=3); rows=[]
for tag,kp in (("fresh",fr),("paper's picks",None)):
    M0,I0=fd.grid(B,L,kp); C=pick(M0); r0,v0=chain(M0,C,I0); C2=pick(M0,first=2015); h0=hedge(*chain(M0,C2,I0))[0]; show(f"{tag}: bills",r0); show("     hedged",h0)
    for nm,idl in (("index by the clock",clock),("index always",half),("Engine A",eng)):
        M1,I1=fd.grid(B,L,kp,idle=idl); r,v=chain(M1,C,I1); move=np.abs(np.diff(v,prepend=0)); r=r-move*5e-4*(ex if nm.startswith("index by") else 1.); r2,v2=chain(M1,C2,I1); r2=r2-np.abs(np.diff(v2,prepend=0))*5e-4; h=hedge(r2,v2)[0]; s=show(f"{tag}: {nm}",r); print("     ",dl(r,r0)); q=show("     hedged",h); print("     ",dl(h,h0),"green days/weeks/months, worst day",np.round(q["green"],1),flush=True); rows+=[["idle",f"{tag} {nm}",s["cagr"],s["sh"],""],["idle",f"{tag} {nm} hedged",q["cagr"],q["sh"],""]]; np.savez(D/f"idle_{tag[:5]}_{nm.split()[0]}_{nm[-1]}.npz",r=r,h=h)
trial(rows)

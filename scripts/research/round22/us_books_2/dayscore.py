"""A score for the day itself: target = opening auction to the same close (rank within the quarter), facts of round 21's table (known before the opening), refitted each January on earlier years. Same learner as the paper book (trees + ridge, all facts / accounts only). -> data/dayscore.npz
Then the same question for the results releases read by round 21 (ev_pr, its own walk-forward score)."""
from us import *
import fd; from retrain import rel, gbm
from scipy.stats import norm
def fit(e,eo,i,tag,first=2014):
    n=len(e["j"]); a=e["a"].astype(int); X=e["X"]; nm=[str(x) for x in e["names"]]; r1=np.where(np.isfinite(eo)&(i>0),1/eo-1,np.nan); r1=np.where((r1>-.8)&(r1<2),r1,np.nan); Y=yr[np.minimum(a+1,T-1)]; qn=a//63; t=(pd.Series(r1).groupby(qn).rank(pct=True)-.5/500).clip(.002,.998); t=norm.ppf(t.values); y=np.where(np.isfinite(r1),t,np.nan); out={}
    for fs in ("all","acct"):
        k=[q for q,x in enumerate(nm) if fs=="all" or x[:2] in("f_","v_") or x=="m_mc"]; pg,pr=np.full(n,np.nan,"f4"),np.full(n,np.nan,"f4")
        for yy in range(first,2027):
            te=np.flatnonzero(Y==yy); f=np.searchsorted(yr,yy); tr=np.flatnonzero((a+2<f)&np.isfinite(y)&(e["mc"]>=5e7)&(e["hs"]<.02))
            if len(tr)<3000 or not len(te): continue
            Bt,E=gbm.bins(X[tr][:,k]); bt=gbm.bins(X[te][:,k],E)[0]; pg[te]=gbm.predict(bt,gbm.fit(Bt,y[tr].astype("f4"),seed=1)); zz=lambda b_:np.where(b_>0,(b_.astype("f4")-16)/16,0).T; A=zz(Bt); G=A.T@A/len(tr); pr[te]=zz(bt)@np.linalg.solve(G+.1*np.eye(len(k))*np.trace(G)/len(k),A.T@y[tr]/len(tr)); del A,Bt
        out[fs+"g"],out[fs+"r"]=rel(pg,a),rel(pr,a); print(tag,fs,"done",flush=True)
    S=np.stack(list(out.values())); return rel(np.where(np.isfinite(S).all(0),np.nansum(S,0),np.nan),a),r1,out
def table(tag,s,r1,i,mc,hs,own_ok):
    for zn,lo,hi in (("50-300",5e7,3e8),("300-2000",3e8,2e9),("2bn+",2e9,1e14)):
        for cn,m0,sg in ((">.98",s>.98,1),(">.95",s>.95,1),("<.05",s<.05,-1),("<.02",s<.02,-1)):
            m=m0&(mc>=lo)&(mc<hi)&(hs<.005)&np.isfinite(r1)&own_ok&(yr[np.maximum(i,0)]>=2014); x=sg*r1[m]; d=pd.Series(x).groupby(i[m]).mean(); late=yr[i[m]]>=2022
            if m.sum()>40: print(f"{tag:14s} {zn:9s} {cn} n {m.sum():5d} gross {100*x.mean():+.2f} med {100*np.median(x):+.2f} up {100*(x>0).mean():.0f}% t {d.mean()/d.std()*len(d)**.5:+.1f} net {100*(x-2*(hs[m]+.0005)).mean():+.2f} | from 2022 {100*x[late].mean():+.2f} ({late.sum()})",flush=True)
if __name__=="__main__":
    L,_=fd.load(); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); e=np.load(RR/"round21/filing_drift_2/data/ev_qo.npz"); n=len(e["j"]); i=np.maximum(L["i"],0)[:n]; s,r1,o=fit(e,L["eo"][:n],i,"reports"); np.savez(D/"dayscore.npz",s=s,**o); f=(own[:n]<3)&L["ok"][:n]; mc,hs=L["mc"][:n],L["hs"][:n]
    g=L["g"][:n]; table("21-day score",g,r1,i,mc,hs,f); table("day score",s,r1,i,mc,hs,f); z=rel(np.where(np.isfinite(s)&np.isfinite(g),s+g,np.nan),e["a"].astype(int)); np.save(D/"dayblend.npy",z); table("both",z,r1,i,mc,hs,f)
    del e
    e=np.load(RR/"round21/filing_drift_2/data/ev_pr.npz"); g=np.load(RR/"round21/filing_drift_2/data/sc_pr_full.npz")["grand"].astype("f8"); j=e["j"].astype(int); P=arr("P"); i=np.minimum(e["a"].astype(int)+1,T-1); ok=np.isfinite(RX[i,j])&np.isfinite(P[i,j])&e["opn"]&e["e"]&(e["px"]>=2); eo=np.where(ok,1/np.maximum(e["g0"],1e-9),np.nan); r1=np.where(ok,1/eo-1,np.nan); r1=np.where((r1>-.8)&(r1<2),r1,np.nan); print("releases filled at an opening",np.isfinite(r1).sum(),"with a score",(np.isfinite(r1)&np.isfinite(g)).sum()); table("release score",g,r1,i,e["mc"],e["hs"].astype("f8"),np.ones(len(g),bool))

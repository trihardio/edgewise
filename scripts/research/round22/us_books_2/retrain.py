"""Filing Drift's 12 models refitted: A on fresh reports only; B fresh only plus trouble and release facts; C all reports plus those facts. One seed, rows to 30 September 2026. -> data/sc_<v>.npz"""
import sys
from us import *
sys.path.insert(0,str(RR/"round20/us_fundamentals")); import gbm; sys.path.insert(0,str(RR/"round21/filing_drift_2"))
def rel(p,a):
    o=np.full(len(p),np.nan,"f4"); s=np.argsort(a,kind="stable"); A,Q=a[s],p[s]
    for x in np.unique(A[np.isfinite(Q)]):
        i,h=np.searchsorted(A,x-250),np.searchsorted(A,x); w=np.sort(Q[i:h][np.isfinite(Q[i:h])]); q=slice(h,np.searchsorted(A,x,side="right"))
        if len(w)>800: o[s[q]]=np.searchsorted(w,Q[q])/len(w)
    return o
def extras(j,s):
    E=pd.read_parquet(RR/"round21/vetoes/data/us_flags.parquet"); g=pd.read_parquet(RR/"round21/filing_drift_2/data/do_not_buy_going_concern.parquet"); E=pd.concat([E,pd.DataFrame({"kind":"going concern","j":g.j.astype("int32"),"k":np.searchsorted(days,g.known_evening.values.astype("datetime64[D]"),"right").astype("int32")})]); o=[]; nm=[]; q=j.astype("i8")*10000+s
    for kd in ("nt","going concern","delisting 3.01","auditor 4.01","accounts wrong 4.02","material weakness 8-K","offer","shelf","s1","resale","f144","sc13d","private sale 3.02","formD","s8","amend","officer 5.02","loan trouble 2.04"):
        x=E[E.kind==kd]; key=np.sort(x.j.values.astype("i8")*10000+x.k.values); a=np.searchsorted(key,q,"right"); k=np.maximum(a-1,0); same=(a>0)&(key[k]//10000==j); o.append(np.where(same,q-key[k],2000.)); n=a-np.searchsorted(key,np.maximum(q-126,j.astype("i8")*10000),"left"); o.append(n.astype("f8")); nm+=["x_age_"+kd,"x_n_"+kd]
    return np.stack(o,1).astype("f4"),nm
def score(v):
    e=np.load(RR/"round21/filing_drift_2/data/ev_qo.npz"); X,a,j=e["X"],e["a"].astype(int),e["j"]; nm=[str(x) for x in e["names"]]; own=np.load(D/"rel_age.npy")[:len(j)]; fresh=~(np.nan_to_num(own,nan=-1)>=3); Y=yr[np.minimum(a+1,T-1)]; out={}
    if v!="A": x2,n2=extras(j,a+1); X=np.hstack([X,x2,own[:,None].astype("f4")]); nm=nm+n2+["x_rel"]
    use=fresh if v!="C" else np.ones(len(j),bool)
    for H in (10,21,42):
        y=np.clip(e[f"y{H}"],-.9,2); y=np.where(use,y,np.nan); qn=a//63; mu,sd=(pd.Series(y).groupby(qn).transform(g).values for g in ("mean","std")); t=np.clip((y-mu)/sd,-3,4)
        for fs in ("all","acct"):
            k=[q for q,n in enumerate(nm) if fs=="all" or n[:2] in("f_","v_") or n=="m_mc"]; pg,pr=np.full(len(a),np.nan,"f4"),np.full(len(a),np.nan,"f4")
            for yy in range(2014,2027):
                te=np.flatnonzero(Y==yy); f=np.searchsorted(yr,yy); tr=np.flatnonzero((a+1+H<f)&np.isfinite(t)); Bt,E=gbm.bins(X[tr][:,k]); bt=gbm.bins(X[te][:,k],E)[0]; pg[te]=gbm.predict(bt,gbm.fit(Bt,t[tr].astype("f4"),seed=1)); zz=lambda b_:np.where(b_>0,(b_.astype("f4")-16)/16,0).T; A=zz(Bt); G=A.T@A/len(tr); pr[te]=zz(bt)@np.linalg.solve(G+.1*np.eye(len(k))*np.trace(G)/len(k),A.T@t[tr]/len(tr)); del A,Bt
            out[f"{H}{fs}g"],out[f"{H}{fs}r"]=rel(pg,a),rel(pr,a)
        print(v,H,"done",flush=True)
    S=np.stack(list(out.values())); g=rel(np.where(np.isfinite(S).all(0),np.nansum(S,0),np.nan),a); np.savez(D/f"sc_{v}.npz",grand=g,**out); y=e["y21"]; b=(e["mc"]>=5e7)&(e["mc"]<3e8)&(e["px"]>=2)&(e["hs"]<.015)&(yr[a]>=2016)&fresh
    for c in (.97,.98,.99): m=b&(g>c)&np.isfinite(y); print(v,f"fresh $50-300m >{c}: n {m.sum()} y21 {100*y[m].mean():+.2f}",flush=True)
if __name__=="__main__": score(sys.argv[1])

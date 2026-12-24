"""Do-not-buy lists in Filing Drift (first auction, plain and hedged) and Insider Scorecard. For each list: what the flagged picks earned against the other picks,
the change to the book with the January choice repeated, and how many random lists of the same size a year (drawn from the same picks) do as well.
veto.py fd|ins [draws]"""
import sys
from us import *
import fd, ins; from hedge import hedge, full
bk,K=sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0
E=pd.read_parquet(RR/"round21/vetoes/data/us_flags.parquet"); g=pd.read_parquet(RR/"round21/filing_drift_2/data/do_not_buy_going_concern.parquet"); E=pd.concat([E,pd.DataFrame({"kind":"going concern","j":g.j.astype("int32"),"k":np.searchsorted(days,g.known_evening.values.astype("datetime64[D]"),"right").astype("int32")})]); BY={kd:{j:np.sort(q.k.values) for j,q in x.groupby("j")} for kd,x in E.groupby("kind")}
def hit(kinds,w,J,I):
    o=np.zeros(len(J),bool)
    for kd in kinds:
        by=BY[kd]
        for n,(j,i) in enumerate(zip(J,I)):
            v=by.get(j)
            if v is not None and not o[n]: a=np.searchsorted(v,i-w,"right"); o[n]=a<len(v) and v[a]<=i
    return o
TR=["nt","nt weak","nt doubt","going concern"]; HARD=TR+["accounts wrong 4.02","delisting 3.01","loan trouble 2.04","forbearance","auditor 4.01"]
SETS={"late notice 21":(["nt"],21),"late notice 63":(["nt"],63),"late notice 126":(["nt"],126),"late notice 252":(["nt"],252),"going concern 63":(["going concern"],63),"going concern 126":(["going concern"],126),"going concern 252":(["going concern"],252),"late or going concern 63":(TR,63),"late or going concern 126":(TR,126),"late or going concern 252":(TR,252),"delisting notice 63":(["delisting 3.01"],63),"delisting notice 126":(["delisting 3.01"],126),"accounts wrong 252":(["accounts wrong 4.02"],252),"auditor change 126":(["auditor 4.01"],126),"loan trouble 126":(["loan trouble 2.04","forbearance"],126),"weakness 8-K 126":(["material weakness 8-K"],126),"distress, all 63":(HARD,63),"distress, all 126":(HARD,126),"distress, all 252":(HARD,252)}
if bk=="fd":
    L,_=fd.load(); B=fd.book(L); J,I=L["j"].astype(int),L["i"]; pool=L["ok"]&(L["mc"]>=5e7)&(L["mc"]<2e9)&(L["g"]>.97)&(yr[np.maximum(I,0)]>=2014); F=B.fwd(21); a="2016-01-01"
    def run(keep=None):
        M,V=fd.grid(B,L,keep); r=chain(M,pick(M)); r2,v2=full(M,V); return r,hedge(r2,v2)[0]
else:
    x,B=ins.load(); J,I=x.j.values.astype(int),x.i.values; pool=x.ok.values&(np.nan_to_num(x[["q3","q5","q10"]].values,nan=-1).max(1)>=.9)&(yr[np.minimum(I,T-1)]>=2013); F=B.fwd(5); a="2013-01-01"
    def run(keep=None): return (ins.book(x,B,keep)[0],)
b=run(); names=("plain","hedged")[:len(b)]; [show("base "+n,q,a) for n,q in zip(names,b)]; rng=np.random.default_rng(1); y=yr[np.minimum(np.maximum(I,0),T-1)]; rows=[]
kp=np.flatnonzero(pool); Jp,Ip=J[kp],I[kp]
for nm,(ks,w) in SETS.items():
    v=np.zeros(len(J),bool); v[kp]=hit(ks,w,Jp,Ip); f,q=F[v&pool],F[pool&~v]; f,q=f[np.isfinite(f)],q[np.isfinite(q)]
    if len(f)<8: print(nm,len(f)); continue
    r=run(~v); t=(f.mean()-q.mean())/np.sqrt(f.var()/len(f)+q.var()/len(q)); D_=[diff(p,o,a) for p,o in zip(r,b)]; line=f"{nm:27s} n{len(f):4d}/{pool.sum()} earn {100*f.mean():+.1f} v {100*q.mean():+.1f} t{t:+.1f} |"+" | ".join(f"{n} {stats(p,a)['cagr']-stats(o,a)['cagr']:+.1f} sh{stats(p,a)['sh']-stats(o,a)['sh']:+.2f} t{d['t']:+.1f} {d['up']}/{d['yrs']}" for n,p,o,d in zip(names,r,b,D_))
    if K:
        nb=np.zeros(K); cnt={u:(v&pool&(y==u)).sum() for u in np.unique(y[kp])}
        for m in range(K):
            u=np.zeros(len(J),bool)
            for yy,c in cnt.items():
                if c: u[rng.choice(kp[(y[kp]==yy)&~v[kp]],min(c,((y[kp]==yy)&~v[kp]).sum()),replace=False)]=True
            nb[m]=stats(run(~u)[0],a)["cagr"]-stats(b[0],a)["cagr"]
        line+=f" | twins beaten {100*(nb<stats(r[0],a)['cagr']-stats(b[0],a)['cagr']).mean():.0f}% (mean {nb.mean():+.1f})"
    print(line,flush=True); rows.append(["veto "+bk,nm,stats(r[0],a)["cagr"],stats(r[0],a)["sh"],f"flagged {len(f)} t {t:.1f}"])
trial(rows)

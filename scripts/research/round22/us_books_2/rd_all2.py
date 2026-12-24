"""Report Day, evening first: what to do with the reports that were not bought in the evening - the opening auction (rd_all.py), only those opening x% up at 09:31, or nothing. Long only."""
from rd_all import *
og=(t.op/t["last"]-1).values; k31=t.k31.values
def bk(v,c=1.):
    s,cut,mv,n,fb=v; x=SC[s]; e=B[15]; ev=np.isfinite(e); up=np.ones(N0,bool) if mv is None else (e/t["last"].values-1>mv)
    if fb=="open": p,f,fee=t.op.values,np.ones(N0,bool),.002
    elif fb=="none": p,f,fee=t.op.values,np.zeros(N0,bool),.002
    else: p,f,fee=k31,og>fb,.001
    P=np.where(ev,e,p); m=(x>cut)&np.isfinite(P)&np.where(ev,up,f); q=np.clip(t.c.values/P-1,-.6,.6)-c*(np.where(ev,4,2)*HS+np.where(ev,.001,fee)); k=np.flatnonzero(m); o=k[np.lexsort((-x[k],I[k]))]; d=I[o]; o=o[np.arange(len(o))-np.searchsorted(d,d,"left")<n]; return np.bincount(I[o],q[o]/n,T)+TB,np.bincount(I[o],np.full(len(o),1/n),T)
FB=("open",0.,.02,"none"); V=list(itertools.product(("g","s","z"),(.9,.95,.98),(None,0.,.02),(5,10,20),FB)); M,W=map(np.array,zip(*[bk(v) for v in V])); M2=np.array([bk(v,2.)[0] for v in V]); rows=[]; ye=yr>=2016; print("versions",len(V))
for fb in FB+("all",):
    k=np.array([q for q,v in enumerate(V) if fb=="all" or v[4]==fb]); C=pick(M[k]-TB,top=20); r,w=chain(M[k],C,W[k]); show(f"rest: {fb}: mean of {len(k)}",M[k].mean(0)); s=show("     best 20 each January",r); s2=show("       2x costs",chain(M2[k],C)); print("       used",w[ye].mean().round(3),flush=True); rows.append(["report day rest",str(fb),s["cagr"],s["sh"],f"2x costs {s2['cagr']:.1f}"])
trial(rows)

"""Report Evening: $500m+ names whose quarterly report was accepted after 16:00; bought in the first minute that trades 5/15/30/60 minutes after the acceptance second (the dearer of the minute's open and close), sold at the next opening, 09:31 or the close. -> data/rd_eve.parquet"""
from us import *
import reportday2 as Q
from reportday import *
E9=ME.parent/"ndx_earnings/data"; d9=np.load(E9/"pan.npz")["days"].astype("datetime64[D]"); ys=pd.Series(YS[j]).str.replace(".","-",regex=False).values; n=160810
tt=pd.to_datetime(pd.read_parquet(RR/"round21/filing_drift_2/data/times.parquet").et).values[:n]; et=np.full(len(I),np.datetime64("NaT"),"datetime64[ns]"); et[:n]=tt; prev=days[np.maximum(I-1,0)]; mn=(et-prev.astype("datetime64[ns]"))/np.timedelta64(1,"m")
k=np.flatnonzero((L["i"]>0)&(L["px"]>=2)&np.isfinite(g)&(own<3)&(hs<.006)&(L["mc"]>=4e8)&(yr[I]>=2013)&(mn>=960)&(mn<1170)); ix={u:v.a.values for u,v in pd.DataFrame(dict(a=k,s=ys[k],d=days[I[k]])).groupby(["s","d"])}; out=[]; print("evening reports",len(k))
for p in sorted((E9/"min3").glob("*.parquet")):
    x=pd.read_parquet(p); x["s"]=x.s.astype(str)
    for (s,t),b in x.groupby(["s","t"],sort=False):
        a=ix.get((s,pd.Timestamp(d9[t])))
        if a is None: continue
        b=b.sort_values("k"); K,O,C=b.k.values,b.open.values,b.close.values; V=b.volume.values; hi=np.fmax(O,C); f=lambda a0,a1,last=False: (lambda u: np.nan if not len(u) else (C[u[-1]] if last else O[u[0]]))(np.flatnonzero((K>=a0)&(K<a1)))
        for q in a:
            r=dict(a=q,mn=mn[q],last=f(-490,-480,True),op=f(570,575),k31=f(571,576),c=f(950,960,True),nev=int(((K>=-480)&(K<-240)).sum()))
            for dl in (5,15,30,60):
                u=np.flatnonzero((K>=np.ceil(mn[q]+dl)-1440)&(K<-240)); r[f"b{dl}"]=hi[u[0]] if len(u) else np.nan; r[f"w{dl}"]=K[u[0]]+1440-mn[q] if len(u) else np.nan; w=u[K[u]<K[u[0]]+30] if len(u) else u; r[f"v{dl}"]=np.nansum(V[w]*C[w]) if len(u) else 0.
            out.append(r)
t=pd.DataFrame(out).drop_duplicates("a"); a=t.a.values; t["i"],t["mc"],t["hs"],t["g"],t["s"],t["z"],t["gap"],t["r1"]=I[a],L["mc"][a],hs[a],g[a],Q.s[a],Q.z[a],gap[a],r1[a]; t.to_parquet(D/"rd_eve.parquet"); print("found",len(t),"with evening bars",(t.nev>0).mean().round(2),"minute held from the acceptance, median by delay",{d:t[f"w{d}"].median().round(0) for d in (5,15,30,60)})

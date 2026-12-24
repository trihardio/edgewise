"""Report Day in minute bars, every report month 2013-2026 ($500m+ names, files of lab ndx_earnings): for each fresh report the prices before, at and after the opening -> data/rd_min.parquet.
last: last regular trade the day before; ev1: first trade 30+ minutes after the acceptance the evening before; pm: last trade 08:00-09:25; op: opening bar; k31..k60, c: last trade before 16:00; c16: first of 16:00"""
from us import *
import reportday2 as Q
from reportday import *
E9=ME.parent/"ndx_earnings/data"; d9=np.load(E9/"pan.npz")["days"].astype("datetime64[D]"); ys=pd.Series(YS[j]).str.replace(".","-",regex=False).values
k=np.flatnonzero((L["i"]>0)&(L["px"]>=2)&np.isfinite(g)&(own<3)&(own>-2)&(hs<.006)&(L["mc"]>=4e8)&(yr[I]>=2013)); ev=pd.DataFrame(dict(a=k,s=ys[k],d=days[I[k]])).groupby(["s","d"]); ix={u:v.a.values for u,v in ev}; out=[]; mm=set()
for p in sorted((E9/"min3").glob("*.parquet")):
    x=pd.read_parquet(p,columns=["s","t","k","open","close"]); x["s"]=x.s.astype(str); n=0; mm.add(p.stem)
    for (s,t),b in x.groupby(["s","t"],sort=False):
        a=ix.get((s,pd.Timestamp(d9[t])))
        if a is None: continue
        b=b.sort_values("k"); K,Op,C=b.k.values,b.open.values,b.close.values
        def f(a0,a1,last=False):
            u=np.flatnonzero((K>=a0)&(K<a1)); return np.nan if not len(u) else (C[u[-1]] if last else Op[u[0]])
        r=dict(last=f(-490,-480,True),e17=f(-420,-240),ev=f(-480,-240,True),pm=f(420,566,True),op=f(570,575),k31=f(571,576),k35=f(575,581),k45=f(585,592),k60=f(600,607),c=f(950,960,True),c16=f(960,966)); n+=1
        for q in a: out.append(dict(a=q,**r))
    print(p.stem,n,flush=True)
t=pd.DataFrame(out); a=t.a.values; t["i"],t["mc"],t["hs"],t["g"],t["s"],t["z"],t["gap"],t["r1"]=I[a],L["mc"][a],hs[a],g[a],Q.s[a],Q.z[a],gap[a],r1[a]; t.to_parquet(D/"rd_min.parquet"); e=pd.Series(k); w=np.isin(days[I[k]].astype("datetime64[M]").astype(str),sorted(mm)); print("months",len(mm),"reports asked",len(k),"in these months",w.sum(),"found",t.a.nunique())
print(t[["last","ev","pm","op","k31","c","c16"]].notna().mean().round(3).to_dict()); q=(t.c/t.op-1)-t.r1; print("opening to close, minutes less table, bps: mean",round(1e4*q.clip(-.2,.2).mean(),1),"median",round(1e4*q.median(),1),"corr",t[["r1"]].join((t.c/t.op-1).rename("m")).clip(-.5,.5).corr().iloc[0,1].round(3))

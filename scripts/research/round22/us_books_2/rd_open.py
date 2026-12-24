"""Report Day against real minutes (lab ndx_earnings' files of the public minute set, names of $500m+ on their report days, random months): what the same picks earned from the first trade, 09:31, 09:35, 09:45, 10:00 to the last trades before 16:00, beside our table's open to close."""
from us import *
import reportday2 as Q
from reportday import *
E9=ME.parent/"ndx_earnings/data"; d9=np.load(E9/"pan.npz")["days"].astype("datetime64[D]"); ys=pd.Series(YS[j]).str.replace(".","-",regex=False).values; X=[]
for p in sorted((E9/"min3").glob("*.parquet"))+sorted((E9/"min").glob("*.parquet")):
    x=pd.read_parquet(p); x["s"]=x.s.astype(str); x["d"]=(d9[x.t.values] if "t" in x else np.array(x.d.astype(str).tolist(),"datetime64[D]")); x=x[(x.k>=565)&(x.k<=965)]; X.append(x[["s","d","k","open","close"]])
X=pd.concat(X).drop_duplicates(["s","d","k"]); print("months",len(set(X.d.values.astype("datetime64[M]"))),"stock-days",len(X[["s","d"]].drop_duplicates()),flush=True)
z,s=Q.z,Q.s; hi=np.fmax(np.fmax(z,s),g); lo=np.fmin(np.fmin(z,s),g); sel=ok&(own<3)&(hs<.005)&(L["mc"]>=5e7)&((hi>.95)|(lo<.05)); k=np.flatnonzero(sel); m0=set(X.d.values.astype("datetime64[M]")); inm=np.array([days[I[a]].astype("datetime64[M]") in m0 for a in k]); by=dict(tuple(X.groupby(["s","d"]))); o=[]
for a in k[inm]:
    b=by.get((ys[a],pd.Timestamp(days[I[a]])))
    if b is None or len(b)<8: continue
    f=lambda k0,k1: (lambda q: q.open.iloc[0] if len(q) else np.nan)(b[(b.k>=k0)&(b.k<k1)].sort_values("k")); c=b[(b.k>=954)&(b.k<=960)].sort_values("k")
    if not len(c): continue
    q959=c[c.k<960]; C=q959.close.iloc[-1] if len(q959) else c.open.iloc[0]; C16=c[c.k==960].open.iloc[0] if (c.k==960).any() else np.nan; o.append(dict(a=a,i=I[a],mc=L["mc"][a],hs=hs[a],r1=r1[a],g=g[a],s=s[a],z=z[a],C16=C16/C-1,first=C/f(570,575)-1,k31=C/f(571,576)-1,k32=C/f(572,577)-1,k35=C/f(575,581)-1,k45=C/f(585,592)-1,k60=C/f(600,607)-1))
t=pd.DataFrame(o); t.to_parquet(D/"rd_open.parquet"); print("picks in these months",inm.sum(),"with $500m+",(L["mc"][k[inm]]>=5e8).sum(),"found in minutes",len(t),"16:00 print against the last trade, bps",(1e4*t.C16.mean()).round(1))
for nm in ("g","s","z"):
    for tag,m,sg in ((">.95",t[nm]>.95,1),(">.98",t[nm]>.98,1),("<.05",t[nm]<.05,-1)):
        q=t[m]; d=lambda c: pd.Series(sg*q[c].clip(-.5,.5)).groupby(q.i).mean(); print(f"{nm} {tag} n {len(q):4d} days {q.i.nunique():3d} | table {100*sg*q.r1.mean():+.2f} | "+" ".join(f"{c} {100*sg*q[c].clip(-.5,.5).mean():+.2f} (t {d(c).mean()/d(c).std()*d(c).notna().sum()**.5:+.1f})" for c in ("first","k31","k32","k35","k45","k60"))+f" | half-spread {1e4*q.hs.mean():.0f} bps")

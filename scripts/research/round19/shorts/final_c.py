"""Delisting notice short: walk-forward (stop x hold x hedge), trading from 2024 (42 notices before... see n). Writes returns_delist_short.csv"""
from delist import *; import itertools
END="2026-11-30"; R_={};
for mult,days,h in itertools.product((2,3,4,8),(3,5,7,14),("none","alt")):
    T,M=sim(mult,days); R_[(mult,days,h)]=(T,book(T,M,.01,.2,1.,None if h=="none" else H.alt,2,end=END))
a=pd.Series({g:stat(v[1],"2022-01-01")["sr"] for g,v in R_.items()}); print("32 rules sr median %.2f min %.2f max %.2f"%(a.median(),a.min(),a.max()))
pk=[];out=[];TT=[]
for Y in (2024,2025,2026):
    sc={g:(lambda x:x.mean()/x.std())(v[1]["2022-01-01":f"{Y-1}-12-31"]) for g,v in R_.items()}; g=max(sc,key=sc.get); pk.append((Y,g)); out.append(R_[g][1][str(Y)]); T=R_[g][0]; TT.append(T[T.t.dt.year==Y])
x=pd.concat(out); T=pd.concat(TT)
def p(n,x): s=stat(x); print(f"{n:22s} cagr {s['cagr']:.1f} sr {s['sr']:.2f} dd {s['dd']:.1f}",years(x))
def redo(**kw):
    o=[]
    for Y,(m,d,h) in pk: T,M=sim(m,d,**kw); o.append(book(T,M,.01,.2,1.,None if h=="none" else H.alt,2,end=END)[str(Y)])
    return pd.concat(o)
print(pk,"n",len(T),"R %.2f"%T.R.mean(),"day t %.2f"%(lambda v:v.mean()/v.std()*len(v)**.5)(T.groupby("t").R.mean()),"days",T.t.nunique()); p("walk-forward",x); p("2x costs",redo(k=2.)); p("1 hour late",redo(late=1)); p("6 hours late",redo(late=6)); p("24 hours late",redo(late=24)); b=x.groupby(x.index.year).sum().idxmax(); p(f"without {b}",x[x.index.year!=b])
print("R without best 5 days %.2f"%T[~T.t.isin(T.groupby("t").R.sum().nlargest(5).index)].R.mean(), "R by type / year",T.groupby(T.t.dt.year).R.agg(["size","mean"]).round(2).T.to_dict())
x.rename("ret").rename_axis("date").round(8).to_csv(HERE/"returns_delist_short.csv")
# luck: the same coins shorted at random hours 10-16 days BEFORE the notice (inside the saved bars), 20 seeds
rng=np.random.default_rng(5); z=[]; sv=dict(BARS)
for s in range(20):
    for k,(A_,i,atr,ty,qv) in sv.items():
        j=max(30,i-int(rng.integers(8,15))*24); 
        pc=np.r_[np.nan,A_[:-1,4]]; tr=np.fmax(A_[:,2],pc)-np.fmin(A_[:,3],pc); BARS[k]=(A_[:max(i,j+2)],j,np.nanmean(tr[j-24:j])/A_[j,1],ty,qv)
    y=redo(); q=stat(y); z.append((q["cagr"],q["sr"]))
z=np.array(z); print("random time before the notice: cagr mean %.1f max %.1f, sr mean %.2f max %.2f"%(z[:,0].mean(),z[:,0].max(),z[:,1].mean(),z[:,1].max()))

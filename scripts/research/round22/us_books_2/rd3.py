"""Report Day at real minute prices ($500m+, all report months): rolling January choice, with and without the rule 'only names that open x% up', entry at the opening print or at 09:31. Twins, luck, costs, trades, returns file."""
from us import *
import itertools
t=pd.read_parquet(D/"rd_min.parquet").drop_duplicates("a"); t=t[t.pre&(t.hs<.005)&t["last"].notna()&t.op.notna()&t.c.notna()&(t.mc>=5e8)].reset_index(drop=True); t["og"]=t.op/t["last"]-1; I=t.i.values; HS=t.hs.values; y=yr[I]
RL={"op":(t.c/t.op-1).clip(-.6,.6).values,"k31":(t.c/t.k31-1).clip(-.6,.6).values,"k35":(t.c/t.k35-1).clip(-.6,.6).values}; SC={s:t[s].fillna(.5).values for s in ("g","s","z")}; OG=t.og.values
def leg(m,sg,n,score,fill,c):
    x=RL[fill]; k=np.flatnonzero(m&np.isfinite(x)); o=k[np.lexsort((-sg*score[k],I[k]))]; d=I[o]; o=o[np.arange(len(o))-np.searchsorted(d,d,"left")<n]; e=sg*x[o]-2*c*(HS[o]+.0005)-c*(.001 if fill=="op" else 0); return np.bincount(I[o],e/n,T),np.bincount(I[o],np.full(len(o),1/n),T),o,e
def book(v,c=1.,SC=SC,fill=None):
    s,cut,gm,n,h,sd=v; x=SC[s]; b=HS<h; f=fill or ("op" if gm is None else "k31"); r,w,o,e=leg(b&(x>cut)&(True if gm is None else OG>gm),1,n,x,f,c)
    if sd=="both": r2,w2,_,_=leg(b&(x<1-cut),-1,n,x,"op" if fill is None else fill,c); r,w=r+r2,w+w2
    return r+TB,w,o,e
V=[v for v in itertools.product(("g","s","z"),(.9,.95,.98),(None,0.,.02,.04),(5,10,20),(.003,.005),("long","both"))]
def mats(c=1.,vs=V,**k): o=[book(v,c,**k)[:2] for v in vs]; return np.array([a for a,_ in o]),np.array([b for _,b in o])
def choose(X,top): return pick(X,top=top)       # X = returns over bills
if __name__=="__main__":
    rows=[]; ye=yr>=2016; fam={"no gap rule, long":[q for q,v in enumerate(V) if v[2] is None and v[5]=="long"],"no gap rule, both":[q for q,v in enumerate(V) if v[2] is None and v[5]=="both"],"gap rule 09:31, long":[q for q,v in enumerate(V) if v[2] is not None and v[5]=="long"],"gap rule 09:31, both":[q for q,v in enumerate(V) if v[2] is not None and v[5]=="both"],"everything":list(range(len(V)))}
    M,W=mats(); M2,_=mats(2.); L35,_=mats(fill="k35"); print("versions",len(V),"reports",len(t))
    for nm,k in fam.items():
        k=np.array(k); X=M[k]-TB; show(f"{nm}: mean of {len(k)}",M[k].mean(0)); show("     2x costs",M2[k].mean(0))
        for top in (5,20):
            C=choose(X,top); r,w=chain(M[k],C,W[k]); s=show(f"     best {top} each January",r); r2=chain(M2[k],C); s2=show("       2x costs",r2); print("       used",w[ye].mean().round(3),"most",w[ye].max().round(2),"green",np.round(s["green"],1),"2026:",[V[k[a]] for a in C[2026][:2]],flush=True); rows.append(["report day minutes",f"{nm} best {top}",s["cagr"],s["sh"],f"2x costs {s2['cagr']:.1f}"]); np.savez(D/f"rd3_{len(rows)}.npz",r=r,w=w,r2=r2)
        show("     everything filled at 09:35, best 20",chain(L35[k],choose(X,20)))
    trial(rows)
    for v in (("g",.95,.02,10,.005,"long"),("z",.95,.02,10,.005,"long"),("g",.9,.02,10,.005,"long"),("z",.95,None,10,.005,"long")):
        r,w,o,e=book(v); s=show(f"simple {v}",r); show("     2x costs",book(v,2.)[0]); m=y[o]>=2016; q=e[m]; print(f"     trades {len(q)} on {len(np.unique(I[o][m]))} days, win {100*(q>0).mean():.0f}% mean {100*q.mean():+.2f} median {100*np.median(q):+.2f} right {100*q[q>0].mean():+.1f} wrong {100*q[q<0].mean():+.1f}")
        rng=np.random.default_rng(1); sh=np.array([stats(book(v,SC={v[0]:rng.permutation(SC[v[0]])})[0])["cagr"] for _ in range(200)]); print(f"     200 shuffled scores, same gap rule: mean {sh.mean():.1f} best {sh.max():.1f} real {s['cagr']:.1f}",flush=True)

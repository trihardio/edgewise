"""Report Evening as a book ($500m+, evening bars exist where the results came out the same evening): bought N minutes after the acceptance, sold at the next close; rest of the reports as Report Day at the opening. Rolling January choice, costs, luck, trades. The evening costs three half-spreads, the close one, 5 bps commission a side."""
from us import *
import itertools, rd3
t=pd.read_parquet(D/"rd_eve.parquet"); t=t[(t.hs<.005)&(t.mc>=5e8)&t["last"].notna()&t.c.notna()].reset_index(drop=True); I=t.i.values; HS=t.hs.values; y=yr[I]; SC={s:t[s].fillna(.5).values for s in ("g","s","z")}
def leg(m,sg,n,score,dl,c,out="c"):
    r=(t[out]/t[f"b{dl}"]-1).clip(-.6,.6).values; k=np.flatnonzero(m&np.isfinite(r)); o=k[np.lexsort((-sg*score[k],I[k]))]; d=I[o]; o=o[np.arange(len(o))-np.searchsorted(d,d,"left")<n]; e=sg*r[o]-c*(4*HS[o]+.001); return np.bincount(I[o],e/n,T),np.bincount(I[o],np.full(len(o),1/n),T),o,e
def book(v,c=1.,SC=SC,out="c"):
    s,cut,mv,dl,n,sd=v; x=SC[s]; u=(t[f"b{dl}"]/t["last"]-1).values; r,w,o,e=leg((x>cut)&((mv is None)|(u>(mv or 0))),1,n,x,dl,c,out)
    if sd=="both": r2,w2,_,_=leg((x<1-cut)&((mv is None)|(u<-(mv or 0))),-1,n,x,dl,c,out); r,w=r+r2,w+w2
    return r+TB,w,o,e
V=[v for v in itertools.product(("g","s","z"),(.9,.95,.98),(None,0.,.02),(5,15,30),(5,10),("long","both"))]
if __name__=="__main__":
    ye=yr>=2016; rows=[]; M,W=map(np.array,zip(*[book(v)[:2] for v in V])); M2=np.array([book(v,2.)[0] for v in V]); MO=np.array([book(v,out="op")[0] for v in V]); print("versions",len(V),"reports with a fill after 5 min",t.b5.notna().sum()); xs=(M[:,ye]-TB[ye]).mean(1)/M[:,ye].std(1)*252**.5; print("excess Sharpe over versions: median",np.median(xs).round(2),"best",xs.max().round(2),"above 0",(xs>0).mean().round(2))
    for sd in ("long","both"):
        k=np.array([q for q,v in enumerate(V) if v[5]==sd]); show(f"{sd}: mean of {len(k)}",M[k].mean(0)); show("     2x costs",M2[k].mean(0)); show("     sold at the opening instead",MO[k].mean(0))
        for top in (5,20):
            C=pick(M[k]-TB,top=top); r,w=chain(M[k],C,W[k]); s=show(f"     best {top} each January",r); s2=show("       2x costs",chain(M2[k],C)); print("       used",w[ye].mean().round(3),"most",w[ye].max().round(2),"green",np.round(s["green"],1),[V[k[a]] for a in C[2026][:2]],flush=True); rows.append(["report evening",f"{sd} best {top}",s["cagr"],s["sh"],f"2x costs {s2['cagr']:.1f}"]); np.savez(D/f"rd_eve_{sd}_{top}.npz",r=r,w=w)
    trial(rows); rng=np.random.default_rng(2)
    for v in (("z",.95,None,15,10,"long"),("z",.95,.02,15,10,"long"),("z",.98,None,15,5,"long"),("g",.95,.02,15,10,"long")):
        r,w,o,e=book(v); s=show(f"simple {v}",r); show("     2x costs",book(v,2.)[0]); m=y[o]>=2016; q=e[m]; print(f"     trades {len(q)} on {len(np.unique(I[o][m]))} evenings, win {100*(q>0).mean():.0f}% mean {100*q.mean():+.2f} median {100*np.median(q):+.2f} right {100*q[q>0].mean():+.1f} wrong {100*q[q<0].mean():+.1f}"); sh=np.array([stats(book(v,SC={v[0]:rng.permutation(SC[v[0]])})[0])["cagr"] for _ in range(200)]); print(f"     200 shuffled scores: mean {sh.mean():.1f} best {sh.max():.1f} real {s['cagr']:.1f}",flush=True)

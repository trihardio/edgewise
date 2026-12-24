"""Report Day, evening first: a strong fresh report ($500m+) accepted after 16:00 is bought 15 minutes later (if it trades; optional: only when already x% up), every other one at the opening print; all sold at the next close. Rolling choice, costs, luck, weekday-free; then on top of fresh Filing Drift's free cash."""
from us import *
import itertools
a=pd.read_parquet(D/"rd_min.parquet").drop_duplicates("a"); a=a[a.pre]; b=pd.read_parquet(D/"rd_eve.parquet")[["a","b5","b15","b30"]]; t=a.merge(b,on="a",how="left"); t=t[(t.hs<.005)&(t.mc>=5e8)&t.c.notna()].reset_index(drop=True); I=t.i.values; HS=t.hs.values; y=yr[I]; N0=len(t); SC={s:t[s].fillna(.5).values for s in ("g","s","z")}; B={d:np.where(t["last"].notna(),t[f"b{d}"],np.nan) for d in (5,15,30)}
def book(v,c=1.,dl=15,SC=SC,sides=None):
    s,cut,mv,n,sd=v; x=SC[s]; r,w=np.zeros(T),np.zeros(T); tr=[]
    for sg,on in ((1,x>cut),(-1,(x<1-cut)&(sd=="both"))):
        e=B[dl]; ev=np.isfinite(e); up=np.ones(N0,bool) if mv is None else sg*(e/t["last"].values-1)>mv; p=np.where(ev,e,t.op.values); m=on&np.isfinite(p)&(~ev|up); q=sg*np.clip(t.c.values/p-1,-.6,.6)-c*((np.where(ev,4,2))*HS+np.where(ev,.001,.002)); k=np.flatnonzero(m); o=k[np.lexsort((-sg*x[k],I[k]))]; d=I[o]; o=o[np.arange(len(o))-np.searchsorted(d,d,"left")<n]; r+=np.bincount(I[o],q[o]/n,T); w+=np.bincount(I[o],np.full(len(o),1/n),T); tr.append((o,q[o],ev[o]))
    return r+TB,w,tr
V=list(itertools.product(("g","s","z"),(.9,.95,.98),(None,0.,.02),(5,10,20),("long","both")))
if __name__=="__main__":
    ye=yr>=2016; rows=[]; M,W=map(np.array,zip(*[book(v)[:2] for v in V])); M2=np.array([book(v,2.)[0] for v in V]); M30=np.array([book(v,dl=30)[0] for v in V]); xs=(M[:,ye]-TB[ye]).mean(1)/M[:,ye].std(1)*252**.5; print("versions",len(V),"excess Sharpe median",np.median(xs).round(2),"best",xs.max().round(2),"above 0",(xs>0).mean())
    for sd in ("long","both"):
        k=np.array([q for q,v in enumerate(V) if v[4]==sd]); show(f"{sd}: mean of {len(k)}",M[k].mean(0)); show("     2x costs",M2[k].mean(0)); show("     evening buy after 30 min",M30[k].mean(0))
        for top in (5,20):
            C=pick(M[k]-TB,top=top); r,w=chain(M[k],C,W[k]); s=show(f"     best {top} each January",r); s2=show("       2x costs",chain(M2[k],C)); print("       used",w[ye].mean().round(3),"days with a trade",(w[ye]>0).mean().round(2),"most",w[ye].max().round(2),"green",np.round(s["green"],1),[V[k[a]] for a in C[2026][:2]],flush=True); rows.append(["report day evening first",f"{sd} best {top}",s["cagr"],s["sh"],f"2x costs {s2['cagr']:.1f}"]); np.savez(D/f"rd_all_{sd}_{top}.npz",r=r,w=w,r2=chain(M2[k],C))
        np.savez(D/f"rd_all_{sd}_mean.npz",r=M[k].mean(0),w=W[k].mean(0),r2=M2[k].mean(0))
    rng=np.random.default_rng(2)
    for v in (("z",.95,None,5,"long"),("z",.95,0.,5,"long"),("z",.95,.02,5,"long"),("z",.98,None,5,"long")):
        r,w,tr=book(v); s=show(f"simple {v}",r); show("     2x costs",book(v,2.)[0]); o,q,ev=tr[0]; m=y[o]>=2016; q,ev,o=q[m],ev[m],o[m]; print(f"     trades {len(q)} on {len(np.unique(I[o]))} days ({ev.sum()} in the evening {100*q[ev].mean():+.2f}, {(~ev).sum()} at the opening {100*q[~ev].mean():+.2f}), win {100*(q>0).mean():.0f}% mean {100*q.mean():+.2f} median {100*np.median(q):+.2f} right {100*q[q>0].mean():+.1f} wrong {100*q[q<0].mean():+.1f} green",np.round(s["green"],1)); sh=np.array([stats(book(v,SC={v[0]:rng.permutation(SC[v[0]])})[0])["cagr"] for _ in range(200)]); print(f"     200 shuffled scores: mean {sh.mean():.1f} best {sh.max():.1f} real {s['cagr']:.1f}",flush=True)
    trial(rows)

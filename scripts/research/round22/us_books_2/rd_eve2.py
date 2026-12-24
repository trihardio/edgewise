from us import *
t=pd.read_parquet(D/"rd_eve.parquet"); t=t[(t.hs<.005)&(t.mc>=5e8)&t["last"].notna()&t.op.notna()&t.c.notna()]; y=yr[t.i.values]; print("reports",len(t),{d:t[f"b{d}"].notna().mean().round(2) for d in (5,15,30,60)})
def ln(nm,q,x,cost):
    f=np.isfinite(x); x=np.clip(x[f],-.5,.5); q=q[f]
    if len(x)<25: return
    n=x-cost*q.hs.values-.001; d=pd.Series(n).groupby(q.i.values).mean(); l=yr[q.i.values]>=2022; print(f"{nm:46s} n {len(x):4d} gross {100*x.mean():+.2f} med {100*np.median(x):+.2f} up {100*(x>0).mean():.0f}% net {100*n.mean():+.2f} t {d.mean()/d.std()*len(d)**.5:+.1f} 2022+ {100*n[l].mean():+.2f} ({l.sum()})")
for sc in ("g","s","z"):
    for lo,hi in ((.98,1.1),(.95,1.1),(.9,1.1),(.3,.7),(-1,.05)):
        q=t[(t[sc]>lo)&(t[sc]<hi)]; sg=-1 if lo<0 else 1; ln(f"{sc} {lo}-{hi} last to opening (cannot be bought)",q,sg*(q.op/q["last"]-1).values,0)
        for d in (5,30): w=q[f"b{d}"]; ln(f"   bought after {d} min, sold at the opening",q,sg*(q.op/w-1).values,4); ln(f"   bought after {d} min, sold at the close",q,sg*(q.c/w-1).values,4)
        w=q.b5; m=(w/q["last"]-1)>.02 if sg>0 else (w/q["last"]-1)<-.02; ln("   after 5 min, already 2% our way, to the close",q[m],sg*(q.c/w-1)[m].values,4)
    print("   dollars in the 30 minutes after 5 min, median",np.nanmedian(t.v5[t[sc]>.95]).round(0))

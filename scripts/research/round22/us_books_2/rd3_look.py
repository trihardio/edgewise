"""Report Day in minute bars, event level: score x gap seen before the opening (last trade 08:00-09:25 over the last regular trade), entry at the opening and at 09:31."""
from us import *
t=pd.read_parquet(D/"rd_min.parquet").drop_duplicates("a"); t=t[t.pre&(t.hs<.005)&t.op.notna()&t.c.notna()&(t.mc>=5e8)]; t["y"]=yr[t.i.values]; t=t[t.y>=2014]
t["pg"]=t.pm/t["last"]-1; t["og"]=t.op/t["last"]-1; t["r"]=(t.c/t.op-1).clip(-.5,.5); t["r31"]=(t.c/t.k31-1).clip(-.5,.5); t["r35"]=(t.c/t.k35-1).clip(-.5,.5); print("events",len(t),"with a pre-market price",t.pg.notna().mean().round(2),"corr of pre-market gap and opening gap",t[["pg","og"]].clip(-.5,.5).corr().iloc[0,1].round(3))
def ln(nm,m,sg,col="r"):
    q=t[m&t[col].notna()]
    if len(q)<30: return
    x=sg*q[col].values; d=pd.Series(x).groupby(q.i.values).mean(); l=q.y.values>=2022; n=x-2*(q.hs.values+.0005); print(f"{nm:44s} n {len(x):5d} {100*x.mean():+.2f} med {100*np.median(x):+.2f} up {100*(x>0).mean():.0f}% t {d.mean()/d.std()*len(d)**.5:+.1f} net {100*n.mean():+.2f} 2022+ {100*n[l].mean():+.2f} ({l.sum()})")
for sc in ("g","s","z"):
    for a,b,nn in ((None,None,"no pre-market trade"),(-1,-.02,"gap < -2%"),(-.02,.0,"-2 to 0"),(0,.02,"0 to 2"),(.02,.05,"2 to 5"),(.05,2,"over 5")):
        gm=t.pg.isna() if a is None else (t.pg>a)&(t.pg<=b)
        ln(f"{sc}>.95 {nn}",gm&(t[sc]>.95),1)
        if sc=="z": ln(f"   entry 09:31",gm&(t[sc]>.95),1,"r31"); ln(f"   middle .3-.7",gm&(t[sc]>.3)&(t[sc]<.7),1); ln(f"   z<.05 SHORT",gm&(t[sc]<.05),-1); ln(f"   z<.05 SHORT 09:31",gm&(t[sc]<.05),-1,"r31")
for c in (.8,.9,.95,.98): ln(f"z>{c} opening gap > 2% known at 09:31, 09:31",(t.og>.02)&(t.z>c),1,"r31"); ln(f"z>{c} opening gap > 2%, 09:35",(t.og>.02)&(t.z>c),1,"r35")

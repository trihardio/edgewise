"""Take the other-spot book apart: funding against gap, coins, days, venues; and the all-spot book from 2024."""
import eng as E, numpy as np, pandas as pd
tb=E.tbill(); V=["bn","by","hl"]; s=E.simple(V,14)
A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); p=E.lay(A,s)
i=pd.DataFrame(A["gain"],E.IDX,A["name"]); fu=pd.DataFrame(A["fund"],E.IDX,A["name"])
for sl in (20,):
    log=[]; x,dep,fo=E.run(A,p,tb,"2021-01-01","2026-11-27",slots=sl,hold=20,log=log)
    t=pd.DataFrame(log,columns="pair a b net w".split()); t["coin"]=t.pair.str.split(":").str[0]; t["L"]=t.pair.str.split(":").str[1]; t["days"]=(t.b-t.a).dt.days
    t["fund"]=[fu[r.pair][(fu.index>=r.a)&(fu.index<r.b)].sum() for r in t.itertuples()]
    c=dict(zip(A["name"],2*(A["cost"]+A["slip"]))); t["cost"]=t.pair.map(c); t["gap"]=t.net-t.fund+t.cost
    t["pnl"]=t.net*t.w*100; t.to_parquet("data/trades_r8.parquet")
    g=t.groupby([t.b.dt.year,t.L.str.startswith("spot")]); z=g.agg(n=("net","size"),win=("net",lambda v:(v>0).mean()),net=("net","mean"),fund=("fund","mean"),gap=("gap","mean"),cost=("cost","mean"),days=("days","median"),pnl=("pnl","sum"),coins=("coin","nunique")); print((z*[1,100,1e2,1e2,1e2,1e2,1,1,1]).round(2).to_string())
    r=t[t.b>="2025"]; k=r.groupby("coin").agg(n=("net","size"),pnl=("pnl","sum"),fund=("fund","sum"),gap=("gap","sum")).sort_values("pnl"); print("2025-26 coins",len(k),"top",k.tail(12).round(2).T.to_string()); print("bottom",k.head(8).round(2).T.to_string()); print("sum pnl",k.pnl.sum().round(1),"top5",k.pnl.tail(5).sum().round(1))
    print(r.groupby("L").pnl.agg(["size","sum"]).round(1).T.to_string())
    print("worst trades",[(q.pair,str(q.a.date()),q.days,round(q.net*100,1)) for q in t.nsmallest(8,"net").itertuples()])

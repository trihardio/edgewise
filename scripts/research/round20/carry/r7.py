"""Add spot markets outside Binance as the long leg."""
import eng as E, numpy as np, pandas as pd
tb=E.tbill(); V=["bn","by","hl"]; s7,s14=E.simple(V,7),E.simple(V,14)
for lab,cb in {"binance spot":[("spot",v) for v in V],"other spot":[(l,v) for l in ("gs","bs") for v in V],"all spot":[(l,v) for l in ("spot","gs","bs") for v in V]}.items():
    A=E.pairs(cb,sqmin=1e6 if lab=="binance spot" else 5e5); print(lab,A["gain"].shape,A["ok"].sum())
    for n,s in (("s7",s7),("s14",s14)):
        q=E.lay(A,s)
        for sl,h in ((10,20),(20,20),(20,10)): E.show(lab+" "+n,A,q,tb,slots=sl,hold=h)

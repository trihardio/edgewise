"""Pair-level models: predict funding and gap together. Perp-perp and spot-perp on Binance, Bybit, Hyperliquid."""
import eng as E, numpy as np, pandas as pd, sys, time
tb=E.tbill(); V=["bn","by","hl"]
sets={"pp":[(a,b) for a in V for b in V if a!=b],"spot":[("spot",v) for v in V]}
for lab,cb,rho in (("spot",sets["spot"],1/3),("pp",sets["pp"],1/3),("pp",sets["pp"],1.0)):
    print("rho",rho); A=E.pairs(cb,rho=rho); F=E.feats(A); print(lab,A["gain"].shape,"rows that may open",A["ok"].sum(),flush=True)
    for kind in ("ridge","gbm"):
        for H in ((7,14) if lab=="pp" else (14,30)):
            p,w=E.fit_pairs(A,F,H,kind=kind)
            if H==(7 if lab=="pp" else 30): print((w/w.abs().sum()*100).round(0).astype(int).to_string()[:1500])
            for slots in ((10,20) if rho<1 else (10,)):
                log=[]
                x,dep,fo=E.run(A,p,tb,"2021-01-01","2026-11-27",slots=slots,hold=H,log=log)
                x2,_,_=E.run(A,p,tb,"2021-01-01","2026-11-27",slots=slots,hold=H,k=2)
                xl,_,_=E.run(A,p,tb,"2021-01-01","2026-11-27",slots=slots,hold=H,lag=1)
                l=np.array([q[3] for q in log]) if log else np.zeros(1)
                print(lab,kind,H,slots,list(E.stats(x,tb).values()),list(E.years(x).values()),"dep",round(dep.mean(),2),"forced",fo,"n",len(l),"win",round((l>0).mean(),2),"2x",E.stats(x2,tb)["xs"],"lag1",E.stats(xl,tb)["xs"],flush=True)

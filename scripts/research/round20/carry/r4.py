import eng as E, pandas as pd, numpy as np, itertools
tb = E.tbill()
V=["bn","by","hl"]
ps = E.simple(V); pm,_ = E.fit_predict(V,14)
pp=[(a,b) for a in V for b in V if a!=b]
for nm,p in (("simple",ps),("model14",pm)):
  for lab,cb in {"bn-by":[("bn","by"),("by","bn")],"pp3":pp,"spot3+pp3":[("spot",v) for v in V]+pp}.items():
    A = E.pairs(cb, p)
    for slots,hold in ((10,14),(20,14),(10,7),(20,30)):
        x,dep,st,nt = E.run(A,tb,"2021-01-01","2026-11-27",slots=slots,hold=hold,leave=.5)
        print(nm,lab,slots,hold,list(E.stats(x,tb).values()),list(E.years(x).values()),"dep",round(dep.mean(),2),"wal",round(st.min(),2),nt,flush=True)

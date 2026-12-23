import eng as E, pandas as pd, numpy as np
tb = E.tbill()
ps = E.simple(["bn","by","hl"]); pm,_ = E.fit_predict(["bn","by","hl"],30)
for nm,p in (("simple",ps),("model",pm)):
  for lab,cb in {"bn":[("spot","bn")],"by":[("spot","by")],"hl":[("spot","hl")],"bn+by":[("spot","bn"),("spot","by")],"all3":[("spot","bn"),("spot","by"),("spot","hl")]}.items():
    A = E.pairs(cb, p)
    for slots,leave in ((10,.5),(20,.5)):
        x,dep,st,nt = E.run(A,tb,"2021-01-01","2026-11-27",slots=slots,hold=30,leave=leave)
        print(nm,lab,slots,list(E.stats(x,tb).values()),list(E.years(x).values()),"dep",round(dep.mean(),2),"wal",round(st.min(),2),nt,flush=True)

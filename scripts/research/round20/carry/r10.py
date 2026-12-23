"""Can the book be better: swapping weak pairs, a higher bar, the price gap in the score, a pair model, other slot counts."""
import eng as E, numpy as np, pandas as pd
tb=E.tbill(); V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); S={n:E.lay(A,E.simple(V,k)) for n,k in (("s7",7),("s14",14),("s30",30))}
g=np.nan_to_num(A["gap"]); s=S["s14"]
E.show("base s14",A,s,tb,slots=10,hold=20)
for sw in (0,.005,.01,.02): E.show("swap",A,s,tb,slots=10,hold=20,swap=sw)
E.show("swap s30",A,S["s30"],tb,slots=10,hold=20,swap=.01); E.show("swap s7",A,S["s7"],tb,slots=10,hold=20,swap=.01)
for h in (2,3): E.show("hurdle",A,s,tb,slots=10,hold=20,hurdle=h)
for h in (10,20): E.show("gap in score",A,s+g/h,tb,slots=10,hold=20,swap=.01)
E.show("mix s7 s14 s30",A,(S["s7"]+s+S["s30"])/3,tb,slots=10,hold=20,swap=.01)
for sl in (5,7,15,30): E.show("slots",A,s,tb,slots=sl,hold=20,swap=.01)
for m in (1,5): E.show("majcap",A,s,tb,slots=10,hold=20,swap=.01,majcap=m)
F=E.feats(A)
for H in (20,40):
    p,w=E.fit_pairs(A,F,H,first=2021); 
    for sw in (None,.01): E.show(f"pair ridge {H}",A,p,tb,slots=10,hold=H,swap=sw)
print((w/w.abs().sum()*100).round(0).T.to_string()[:900])

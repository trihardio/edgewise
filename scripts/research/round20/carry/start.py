"""If the paper account opens on a given day with nothing: how fast does it fill, and what did it make to 21 December 2026?"""
import eng as E
tb=E.tbill(); V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); s=E.lay(A,E.simple(V,14))
for a in ("2025-01-01","2025-07-01","2026-01-01","2026-04-01","2026-07-01","2026-10-01","2026-11-01","2026-12-05"):
    log=[]; x,dep,fo=E.run(A,s,tb,a,"2026-12-21",slots=10,hold=20,leave=.5,swap=.02,gu=.05,log=log); n=len(x)
    print(a,"days",n,"made %",round(((1+x).prod()-1)*100,2),"T-bill %",round(sum(tb[-n-1:-1])*100,2),"money at work after 7, 30, 90 days",[round(float(dep.iloc[min(k,n-1)]),2) for k in (7,30,90)],"last",round(float(dep.iloc[-1]),2),"closed",len(log))

"""Leave when the perp closes more than x above the spot. Judged to 30 November; December shown apart."""
import eng as E
tb=E.tbill(); V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); S={k:E.lay(A,E.simple(V,k)) for k in (7,14,30)}
for k in (7,14,30):
    for sl in (10,20):
        for gu in (None,.02,.03,.05,.10):
            x,dep,fo=E.run(A,S[k],tb,"2021-01-01","2026-12-21",slots=sl,hold=20,swap=.02,gu=gu); a=x[:"2026-11-30"]; d=x["2026-12-01":]
            print(k,sl,gu,"to Nov",list(E.stats(a,tb).values()),"years",list(E.years(a).values()),"| Dec %",round(((1+d).prod()-1)*100,2),flush=True)

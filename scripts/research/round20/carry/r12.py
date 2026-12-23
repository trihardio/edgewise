"""Before December only: does closing a pair when the perp slips under the spot help? And slot counts with measured costs."""
import eng as E
tb=E.tbill(); V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); S={k:E.lay(A,E.simple(V,k)) for k in (7,14,30)}
for k in (7,14):
    for gx in (None,.005,.01,.02): E.show(f"s{k} gx",A,S[k],tb,end="2026-11-28",slots=10,hold=20,swap=.02,gx=gx)
for sl in (15,20,30): E.show("s14 slots",A,S[14],tb,end="2026-11-28",slots=sl,hold=20,swap=.02,gx=.01)
for h in (30,40,60): E.show("s14 hold",A,S[14],tb,end="2026-11-28",slots=10,hold=h,swap=.02,gx=.01)

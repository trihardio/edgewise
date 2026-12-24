"""The other reading of the lead: the earnings release comes a week or more BEFORE the 10-Q. What the picks earn by the size of that gap: bought at the report (qo), at the release with figures read from it (pr), at the release with perfect hindsight (po)."""
from us import *
L=RR/"round21/filing_drift_2/data"; tt=lambda f,q: f"{len(f):4d} {100*f.mean():+.1f} v {100*q.mean():+.1f} t{(f.mean()-q.mean())/np.sqrt(f.var()/len(f)+q.var()/len(q)):+.1f}"
for v,sc in (("qo","full3"),("pr","full"),("po","full"),("base","full3")):
    e=np.load(L/f"ev_{v}.npz"); nm=[str(x) for x in e["names"]]; g=np.load(L/f"sc_{v}_{sc}.npz")["grand"]; age=e["X"][:,nm.index("g_age")]; lead=e["a0"]-e["a"]; ok=(e["px"]>=2)&(e["hs"]<.015)&(yr[np.minimum(e["a"],T-1)]>=2014)
    for bn,(lo,hi) in BANDS.items():
        for c in (.97,.98):
            for h in ("y21","y42"):
                F=e[h]; p=ok&(e["mc"]>=lo)&(e["mc"]<hi)&(g>c)&np.isfinite(F); z=lambda m:(F[p&m],F[p&~m])
                if v in("qo","base"): print(v,bn,c,h,"release 5+ sessions ago",tt(*z(age>=6)),"| 2-5",tt(*z((age>=2)&(age<6))),"| none/same day",tt(*z(~(age>=2))),"| 10+",tt(*z(age>=11)))
                else: print(v,bn,c,h,"bought 5+ sessions before the report",tt(*z(e["e"]&(lead>=5))),"| on the release at all",tt(*z(e["e"])))

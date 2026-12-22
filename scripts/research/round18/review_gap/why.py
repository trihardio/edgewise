"""Where the no-crash book gains or falls most. Writes out_why.txt"""
import numpy as np, pandas as pd, bt
L=[]
for mode in ("sealed","design"):
    D=bt.Data(mode)
    for c in (True,False):
        d,tr=bt.run(D,crash=c); dd=d.E/d.E.cummax()-1; e=dd.idxmin(); s=d.E[:e].idxmax(); r=d.E.pct_change()
        L.append(f"{mode} crash={c}: dd {dd.min()*100:.2f}% {s:%F %H}->{e:%F %H}; biggest hour {r.max()*100:+.2f}% {r.idxmax():%F %H}, worst {r.min()*100:+.2f}% {r.idxmin():%F %H}")
        tr["net"]=tr.fund+tr.gap-tr.cost
        for x in pd.concat([tr.nlargest(3,"net"),tr.nsmallest(3,"net")]).itertuples(): L.append(f"    {x.sym} {x.t:%F %H}->{x.out:%F %H} {x.why} n {x.n:.0f} fund {x.fund:.0f} gap {x.gap:.0f} g_out {x.g_out:.3f}")
print("\n".join(L)[:3900]); (bt.H/"out_why.txt").write_text("\n".join(L)+"\n")

"""Book with its crash exits filled at the prices real trades printed. Usage: tickrun.py <mode>. Writes out_tick_<mode>.txt"""
import sys, numpy as np, pandas as pd, bt
mode=sys.argv[1]; D=bt.Data(mode); d=pd.read_csv(bt.H/f"cache/{mode}_ticks.csv",parse_dates=["out"]).drop_duplicates(["sym","out"]); L=[]
t0,_=bt.run(D); T=bt.run(D)[1]; n=(T.why=="crash").sum()
c="model s2_250 s2 s10 s30 s60 s300".split(); g=d[c]*100
L.append(f"{len(d)} of {n} crash exits rebuilt. gap sold %, mean "+str(g.mean().round(2).to_dict())); L.append("   median "+str(g.median().round(2).to_dict()))
x=(d.s10-d.model)*100; L.append(f"   real (10 s, $2,500) minus model: mean {x.mean():+.2f} points, standard error {x.std()/len(x)**.5:.2f}, median {x.median():+.2f}; the model takes back 0.35 + 0.20")
for w in ("s2_250","s2","s10","s30","s60","s300"):
    y=d.dropna(subset=[w]); miss=y[w].mean()-y.model.mean(); tk={(a,b):v for a,b,v in zip(y.sym,y.out,y[w])}
    for k in (1.0,2.0):
        r,tr=bt.run(D,tick=tk,hair=max(miss,.0),k=k); s=bt.summ(r,tr); L.append(f"crash exits at real trades {w:7} {k:.0f}x cost {s['yr']:+.2f}%/yr dd {s['dd']:.2f}% green {s['green']:.0f}% gap {s['gap']:.2f} cost {s['cost']:.2f} | "+" ".join(f"{a}:{b:+.2f}" for a,b in bt.years(r).items()))
print("\n".join(L)); (bt.H/f"out_tick_{mode}.txt").write_text("\n".join(L)+"\n")

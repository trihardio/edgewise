"""The book on their one-minute coverage only (round17 m1b files) against mine. Writes out_coverage.txt"""
import pandas as pd, bt
D=bt.Data("sealed"); have=set(map(tuple,pd.read_csv(bt.H.parents[1]/"round17/gap/cache/m1b.log.csv")[["sym","day"]].astype(str).to_numpy())); L=[]
for nm in ("all days","their days"):
    if nm!="all days": D.ev={u:x[[(s,str(pd.Timestamp(t*60,unit="s"))[:10]) in have for s,t in zip(x.sym,x.tmin)]] for u,x in D.ev.items()}
    s=bt.summ(*bt.run(D)); L.append(f"{nm}: {s['yr']:.2f}%/yr, crash exits {s['crash_yr']:.0f} a year")
print("\n".join(L)); (bt.H/"out_coverage.txt").write_text("\n".join(L)+"\n")

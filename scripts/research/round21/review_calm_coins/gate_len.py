"""Does the bitcoin gate hang on 200 days? The 12 bull versions with a stop, equal parts, 2022-26. And where the ungated versions differ from the lab's."""
import sys;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
from sim import *
V=pd.read_parquet(R+"V_lab.parquet")
for w in(30,90,180):
    L=pd.read_parquet(f"scripts/research/round21/calm_coins/data/gated_vol{w}.parquet").reindex(V.index)
    for c in L:
        p=c.split("|")
        if p[4]!="always": continue
        k=next(k for k in V if k.split("/")[0]==str(w) and k.split("/")[1]==p[1] and k.split("/")[2]==p[2] and float(k.split("/")[3])==float(p[3]) and k.endswith("always"))
        d=(V[k]-L[c]); print(k,"corr",round(V[k].corr(L[c]),3),"biggest gap",d.abs().idxmax().date(),round(d[d.abs().idxmax()],3))
m=M("lab"); b=m.D["close"]["BTCUSDT"]; B=[v for v in GRID if v[4]=="bull" and v[3]]
for n in(50,100,150,200,250,300):
    m.bull=(b>b.rolling(n).mean()).shift(1,fill_value=False).values
    r=pd.concat([m.version(*v) for v in B],axis=1).mean(axis=1); print(n,stats(r[r.index.year>=2022]),flush=True)

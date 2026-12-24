import sys,time;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
from sim import *
l=pd.read_csv("scripts/research/round21/calm_coins/returns_calm_in_bulls.csv",index_col=0,parse_dates=True).ret; print("LAB",stats(l))
for uni in("lab","all"):
    t=time.time(); m=M(uni); print("\n=====",uni,len(m.cols),m.idx[m.t0],flush=True)
    a=m.D["close"].notna().sum(axis=1); f=m.D["fund"].notna().sum(axis=1)
    print("coins alive year end",a.groupby(a.index.year).last().to_dict(),"with funding",f.groupby(f.index.year).last().to_dict())
    V=pd.DataFrame({"/".join(map(str,v)):m.version(*v) for v in GRID}); V.to_parquet(R+f"V_{uni}.parquet"); print(round(time.time()-t),"s")
    c=chain(V,log=uni=="lab"); print("CHAIN",stats(c),"corr with lab",round(l.corr(c),4),flush=True); c.rename("ret").to_csv(R+f"chain_{uni}.csv",index_label="date")
    print("2027 picks",(V.mean()/V.std()*365**.5).nlargest(5).round(2).to_dict())
    for n in V.columns:
        if n.endswith("/bull"): print(n,stats(V[n][V.index.year>=2022]))
    for g in("always","bear","broad","narrow"): print(g,stats(V[[n for n in V if n.endswith("/"+g)]].mean(axis=1)))

import sys; sys.path.insert(0, "scripts/research/round20/review_carry")
import cc, numpy as np, pandas as pd
pre=cc.prep(7); T=[]; r=cc.run(pre,trades=T)
t=pd.DataFrame(T); t["coin"]=[cc.C[c] for c in t.c]; t["pct"]=t.pnl/t.n0*100; t["fp"]=t.fund/t.n0*100; t["d0"]=[cc.IDX[i].date() for i in t.d0]; t["d1"]=[cc.IDX[i].date() for i in t.out]
t["y"]=[x.year for x in t.d1]
print(t.groupby("why").agg(n=("pct","size"),pct=("pct","mean"),pnl=("pnl","sum")).round(3))
print(t.nsmallest(14,"pct")[["coin","s","p","d0","d1","why","pct","fp"]].round(1).to_string())
print(t.nlargest(10,"pct")[["coin","s","p","d0","d1","why","pct","fp"]].round(1).to_string())
print(r.nsmallest(10).round(4).to_dict())
t.to_pickle("scripts/research/round20/review_carry/data/t_fix.pkl")
L=pd.read_csv("scripts/research/round20/carry/returns_small_coin_carry.csv",index_col=0,parse_dates=True).ret
print("lab worst", L.nsmallest(8).round(4).to_dict())
for d in pd.date_range("2026-12-01","2026-12-08",tz="UTC"):
    i=cc.IDX.get_loc(d); c=cc.C.index("EVAA"); print(d.date(), {v:[round(cc.S[v][f][i,c],3) for f in "oc"] for v in ("gs","bs")}, {v:[round(cc.P[v][f][i,c],4) for f in "ohcf"] for v in ("bn","by")})

import sys; sys.path.insert(0, "scripts/research/round20/review_carry")
import cc, numpy as np, pandas as pd, itertools, pickle
out={}
for N in (7,14,30):
    pre=cc.prep(N)
    for sl,ho,le,sw in itertools.product((10,20),(10,20,40),(0.,.5),(False,True)):
        out[N,sl,ho,le,sw]=cc.run(pre,sl,ho,le,sw)
G=pd.DataFrame(out); G.to_pickle("scripts/research/round20/review_carry/data/grid.pkl")
tb=pd.Series(cc.TB,cc.IDX).reindex(G.index)
ch=[]; pk={}
for y in range(2021,2027):
    past=G[G.index.year<y].sub(tb[tb.index.year<y],axis=0).mean(); k=past.idxmax(); pk[y]=k; ch.append(G.loc[G.index.year==y,k])
r=pd.concat(ch); print("chain",*cc.stats(r)); print({k:tuple(map(float,v)) for k,v in pk.items()})
print("ex21",cc.stats(r["2022":])[0]); print("25-26",cc.stats(r["2025":])[0]); print("Dec26 %.2f"%(((1+r["2026-12":]).prod()-1)*100))
s=G["2021":]; a=pd.Series({k:cc.stats(s[k],0)[0]["cagr"] for k in s}); print("all settings cagr 21-26 min/med/max",a.min(),a.median(),a.max())
a=pd.Series({k:cc.stats(s[k]["2025":],0)[0]["cagr"] for k in s}); print("all settings cagr 25-26 min/med/max",a.min(),a.median(),a.max(), "T-bill", round(tb["2025":].mean()*36500,2))
r.rename("ret").to_csv("scripts/research/round20/review_carry/data/chain_mine.csv")
L=pd.read_csv("scripts/research/round20/carry/returns_small_coin_carry.csv",index_col=0,parse_dates=True).ret; L.index=L.index.tz_localize("UTC")
z=pd.concat([r,L],axis=1).dropna(); print("corr with lab daily %.2f"%z.corr().iloc[0,1]); d=(z.iloc[:,0]-z.iloc[:,1]); print({str(k.date()):round(v,4) for k,v in d[d.abs().nlargest(14).index].items()})

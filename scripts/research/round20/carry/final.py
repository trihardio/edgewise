"""Survivor files from the grid of roll.py: the rolling chain (returns_small_coin_carry.csv), and what the rule would hold on the last day."""
import eng as E, roll, pickle, numpy as np, pandas as pd
tb=E.tbill(); g=pickle.load(open("data/grid.pkl","rb")); x,pick=roll.chain(g); T=pd.Series(tb,E.IDX)
sc={k:(v[0]-T.reindex(v[0].index)).mean() for k,v in g.items() if k[0][0]!="v"}; print("picks",pick,"for 2027:",max(sc,key=sc.get))
x.index=x.index.date; pd.DataFrame({"date":x.index,"ret":x.round(8).to_numpy()}).to_csv("returns_small_coin_carry.csv",index=False); x.index=pd.DatetimeIndex(x.index,tz="UTC")
print("chain",E.stats(x,tb),E.years(x)); d=x["2026-12-01":]; print("Dec",round(((1+d).prod()-1)*100,2),"without best year",E.stats(x["2022":],tb)); y25=x["2025":]; print("2025-26",E.stats(y25,tb),"plain sharpe",round(x.mean()/x.std()*365**.5,2))
dd=(1+x).cumprod(); dd=dd/dd.cummax()-1; print("longest under water days",int((dd<-1e-9).astype(int).groupby((dd>=-1e-9).cumsum()).sum().max()))
V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); log=[]
z,dep,fo=E.run(A,E.lay(A,E.simple(V,14)),tb,"2020-03-01","2026-12-21",slots=10,hold=20,leave=.5,swap=.02,gu=.05,log=log); z=z["2021":]
print("one fixed rule (s14, 10 slots, gap stop 5%)",E.stats(z,tb),E.years(z)); pd.DataFrame({"date":z.index.date,"ret":z.round(8).to_numpy()}).to_csv("data/returns_fixed_rule.csv",index=False)
t=pd.DataFrame(log,columns="pair a b net w".split()); t=t[t.b>="2021"]; print("trades",len(t),"win",round((t.net>0).mean()*100,1),"avg net %",round(t.net.mean()*100,2),"median",round(t.net.median()*100,2),"coins",t.pair.str.split(":").str[0].nunique(),"entry days",t.a.nunique(),"median hold",(t.b-t.a).dt.days.median(),"worst",round(t.net.min()*100,1))
s=E.lay(A,E.simple(V,14)); d=E.IDX.get_indexer([pd.Timestamp("2026-12-21",tz="UTC")])[0]; e=s[d]*20-2*(A["cost"]+A["slip"]); o=[j for j in np.argsort(-np.nan_to_num(np.where(A["ok"][d],e/A["cap"],np.nan),nan=-9)) if A["ok"][d,j]][:14]
print("top pairs on 21 Dec 2026: pair, funding bps/day, net of costs over 20 days %",[(str(A["name"][j]),round(float(s[d,j])*1e4,1),round(float(e[j])*100,2)) for j in o])

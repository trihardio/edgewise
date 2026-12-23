"""What could be wrong: coverage of coins with no spot, spot opens that are stale, the days both legs blew apart, one coin's share, holding by coin."""
import eng as E, numpy as np, pandas as pd
tb=E.tbill(); V=("bn","by","hl"); A=E.pairs([(l,v) for l in ("spot","gs","bs") for v in V],sqmin=5e5); s=E.lay(A,E.simple(V,14)); K=dict(slots=10,hold=20,swap=.02)
# 1 signals that had no spot anywhere: what share of paying coin-days is untradable
have=set(A["coin"]); tot=mis=0
for v in V:
    f=E.P(v,"f"); q=E.P(v,"q").rolling(30,min_periods=15).median().shift(1)>=5e6; m=(np.minimum(f.rolling(3).mean(),f.rolling(14,min_periods=11).mean()).shift(1)>1e-3)&q
    for y in (2024,2025,2026): print(v,y,"coin-days above 10 bps",int(m.loc[str(y)].sum().sum()),"with no spot leg",int(m.loc[str(y),[c for c in m if c not in have]].sum().sum()),end="; ")
print()
log=[]; x,dep,fo=E.run(A,s,tb,"2021-01-01","2026-11-27",log=log,**K); t=pd.DataFrame(log,columns="pair a b net w".split()); t["coin"]=t.pair.str.split(":").str[0]; t["pnl"]=t.net*t.w*100
print("trades",len(t),"coins",t.coin.nunique(),"win",round((t.net>0).mean(),3),"avg net %",round(t.net.mean()*100,2),"median hold",(t.b-t.a).dt.days.median())
k=t[t.b>="2025"].groupby("coin").pnl.sum().sort_values(ascending=False); print("2025-26 share of the best 1, 5, 10 coins",[round(k.head(n).sum()/k.sum(),2) for n in (1,5,10)],"coins",len(k),"losing",int((k<0).sum()))
best=set(k.index[:10]); B={a:(b[:,[c not in best for c in A["coin"]]] if isinstance(b,np.ndarray) and b.ndim==2 else b[[c not in best for c in A["coin"]]] if isinstance(b,np.ndarray) else b) for a,b in A.items()}
E.show("without the 10 best coins of 2025-26",B,s[:,[c not in best for c in A["coin"]]],tb,**K)
# 2 the worst days of the book
w=x.nsmallest(8); print("worst days",[(str(d.date()),round(v*100,2)) for d,v in w.items()])
print("10-11 Oct 2025",(x["2025-10-09":"2025-10-13"]*100).round(2).tolist(),"5 Aug 2024",(x["2024-08-04":"2024-08-06"]*100).round(2).tolist(),"May 2022",(x["2022-05-08":"2022-05-14"]*100).round(2).tolist(),"FTX",(x["2022-11-07":"2022-11-12"]*100).round(2).tolist())
m=x.resample("ME").apply(lambda r:(1+r).prod()-1); print("green months",round((m>0).mean(),3),"worst month %",round(m.min()*100,2),"green days",round((x>0).mean(),3))
T=pd.Series(tb,E.IDX).reindex(m.index,method="nearest")*30; print("months above T-bill",round((m>T).mean(),3),"2025-26",round((m["2025":]>T["2025":]).mean(),3)); print("2026 months %",(m["2026"]*100).round(2).tolist()); print("2025 months %",(m["2025"]*100).round(2).tolist())
# 3 stale spot: use the spot bar's mid of open and previous close; and the open one day's range away
a=pd.DataFrame({c:E.P("gs","o")[c]/E.P("gs","c")[c].shift(1)-1 for c in E.P("gs","o")}); print("Gate open against its own last close, abs bps median/95/99",(a.stack().abs().quantile([.5,.95,.99])*1e4).round(1).tolist())
t.to_parquet("data/trades_r11.parquet")

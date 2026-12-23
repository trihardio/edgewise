"""Coins without Binance spot: which have another spot market, how wide is the gap, what is left without any."""
import eng as E, numpy as np, pandas as pd, dl_spot
L=dl_spot.need(); have={v:set(E.P(v,"o").columns) for v in ("gs","bs")}
mis=[c for c in L if not any(c in h for h in have.values())]
q=E.P("bn","q"); alive=[c for c in mis if c in E.P("bn","o") and E.P("bn","o")[c].last_valid_index()>=pd.Timestamp("2026-11-25",tz="UTC")]
print(len(L),"need;",len(mis),"without; of these still trading as perp",len(alive)); print(mis[:80]); 
for v in ("gs","bs"):
    o,qq=E.P(v,"o"),E.P(v,"q"); cs=[c for c in o if c in E.P("bn","o")]
    g=(E.P("bn","o")[cs]/o[cs]-1); lq=(qq[cs].rolling(30,min_periods=15).median().shift(1)>=5e5)&(q[cs].rolling(30,min_periods=15).median().shift(1)>=5e6)
    G=g.where(lq); print(v,"coins",len(cs),"coin-days liquid",int(lq.sum().sum()),"|gap|<3%",round(float((G.abs()<.03).sum().sum()/lq.sum().sum()),3)); print((G.stack().quantile([.01,.05,.25,.5,.75,.95,.99])*1e4).round(0).tolist(), "by year n", lq.sum(axis=1).groupby(E.IDX.year).mean().round(0).tolist())

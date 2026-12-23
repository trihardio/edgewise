"""OKX as a fourth short venue with Binance's (else Bybit's) perp price standing in for its own: is the funding there worth the real price download?"""
import eng as E, numpy as np, pandas as pd, panel
D=E.D; f={}
for x in sorted((D/"okx_fund").glob("*.parquet")):
    d=pd.read_parquet(x); r=pd.Series(pd.to_numeric(d.funding_rate,errors="coerce").to_numpy(),index=pd.to_datetime(d.funding_time,unit="ms",utc=True)).dropna(); f[x.stem]=panel.paid(r[~r.index.duplicated()].sort_index())
F=pd.DataFrame(f).reindex(E.IDX); E._c["okx","f"]=F
for k in "ohlcq":
    a,b=E.P("bn",k),E.P("by",k); cs=[c for c in F if c in a or c in b]
    E._c["okx",k]=pd.DataFrame({c:(a[c] if c in a and c in b and a[c].notna().sum()>=b[c].notna().sum() or c not in b else b[c]).where(F[c].notna()) for c in cs})
y=E.IDX.year; o=E.P("bn","f"); cs=[c for c in F if c in o]; d=(F[cs]-o[cs]); q=E.P("bn","q")[cs].rolling(30,min_periods=15).median().shift(1)>=5e6
print("OKX less Binance funding %/yr, liquid coins: mean",(d.where(q).mean(axis=1).groupby(y).mean()*36500).round(1).to_dict(),"mean abs",(d.where(q).abs().mean(axis=1).groupby(y).mean()*36500).round(1).to_dict())
tb=E.tbill(); V=("bn","by","hl")
for lab,v in (("3 venues",V),("4 with OKX",V+("okx",)),("bn+okx",("bn","okx"))):
    S={"s7":E.simple(v,7),"s14":E.simple(v,14)}; A=E.pairs([(l,x) for l in ("spot","gs","bs") for x in v],sqmin=5e5); print(lab,A["gain"].shape)
    for s in S:
        for sl in (10,20): E.show(lab+" "+s,A,E.lay(A,S[s]),tb,slots=sl,hold=20)

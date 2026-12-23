"""First look: what funding paid by year, and how long high funding lasts (Binance, coins with spot)."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
r = lambda v, f: pd.read_parquet(D / f"p_{v}_{f}.parquet")
f, o, q, s, sq = r("bn","f"), r("bn","o"), r("bn","q"), r("spot","o"), r("spot","q")
c = [x for x in f if x in s]
f, o, q, s, sq = (x[c] for x in (f,o,q,s,sq))
liq = ((q.rolling(30,min_periods=20).median()>=5e6)&(sq.rolling(30,min_periods=20).median()>=1e6)).shift(1,fill_value=False)&s.notna()&o.notna()
tb = pd.read_parquet(D/"tbill.parquet").tbill
y = f.index.year
print("mean funding %/yr by year: BTC, ETH, SOL, median liquid coin, mean liquid, mean top-20 by 7d funding (gross)")
m7 = f.rolling(7,min_periods=6).mean().shift(1).where(liq)
rk = m7.rank(axis=1,ascending=False)
top = f.where(rk<=20).mean(axis=1)
out = pd.DataFrame(dict(n=liq.sum(axis=1),BTC=f.BTC,ETH=f.ETH,SOL=f.SOL,med=f.where(liq).median(axis=1),mean=f.where(liq).mean(axis=1),top20=top))
z = out.groupby(y).mean(); z.iloc[:,1:]*=36500; z["tbill"]=tb.groupby(tb.index.year).mean()
print(z.round(1).to_string())
print("\nAfter 7d-mean funding in a bucket (bps/day): mean funding bps/day over next 1-7, 8-14, 15-30, 31-60 days")
F=f.where(liq|True)
fw={}
for a,b in ((0,7),(7,14),(14,30),(30,60)):
    w=b-a; fw[f"{a}-{b}"]=F.rolling(w,min_periods=w//2).mean().shift(-(b-1))
for A,B in (("2020","2022"),("2023","2024"),("2025","2026")):
    M=m7[A:B]*1e4
    bk=pd.cut(M.stack(),[-1e9,-20,-5,0,2,3.1,5,8,12,20,40,1e9])
    t=pd.DataFrame({k:(v[A:B]*1e4).stack().reindex(bk.index) for k,v in fw.items()}); t["n"]=1.0
    g=t.groupby(bk.to_numpy(),observed=True).agg({**{k:"mean" for k in fw},"n":"sum"})
    print(A,B); print(g.round(1).to_string())

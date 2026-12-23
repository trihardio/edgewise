import pandas as pd, numpy as np
D="scripts/research/round20/carry/data/"
for v in ("bn","by","hl","spot","gs","bs"):
    o=pd.read_parquet(D+f"p_{v}_o.parquet"); 
    s=f"{v} {o.shape} {o.index[0].date()} {o.index[-1].date()} live now {int(o.iloc[-1].notna().sum())} by yr "+str(o.notna().sum(axis=1).groupby(o.index.year).mean().round(0).astype(int).tolist())
    if v in("bn","by","hl"):
        f=pd.read_parquet(D+f"p_{v}_f.parquet"); m=(o.notna()&f.reindex(columns=o.columns).isna()).sum().sum()/o.notna().sum().sum(); s+=f" missing funding {m:.3f} min {f.min().min():.3f} max {f.max().max():.3f}"
    print(s)
print(pd.read_parquet(D+"tbill.parquet").iloc[[0,-1]]); print(o.iloc[-1:, :3])
r=pd.read_csv("scripts/research/round20/carry/returns_small_coin_carry.csv"); print(r.head(3),r.tail(2),len(r))
r=pd.read_csv("scripts/research/round20/carry/returns_reverse_carry.csv"); print(r.head(3),r.tail(2),len(r))

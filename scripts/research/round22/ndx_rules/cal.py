from panel import *
v = pd.read_parquet(D / "sp_events.parquet"); a = v[(v.side == "add") & v.ann.notna()]; g = a.groupby("ann").agg(n=("t", "size"), eff=("eff", "first")); g["wd"] = g.index.day_name().str[:3]; b = g[(g.n >= 4) | (g.index.month.isin([3, 6, 9, 12]) & (g.index.day <= 14) & (g.n >= 3))]
print(" ".join(f"{d.date()}{r.wd}:{r.n}" for d, r in b.iterrows()))
x = v[v.side == "add"]; print(x.groupby([x.eff.dt.year, "ix"]).size().unstack().T.to_string()); print(x[x.ann.notna()].groupby([x.eff.dt.year, "ix"]).size().unstack().T.to_string())

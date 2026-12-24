from panel import *
v = pd.read_parquet(D / "sp_events.parquet"); x = v[(v.eff >= "2026-06-01")]; x = x.assign(z=x.side.str[0] + x.ix.str[0] + ":" + x.t)
for (e, a), g in x.groupby(["eff", "ann"], dropna=False): print(e.date(), a.date() if a == a else "?", " ".join(g.z))

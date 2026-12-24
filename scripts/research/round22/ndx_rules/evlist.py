from data import *
v = events(); v["y"] = v.eff.str[:4].astype(int)
for (e, a), g in v[v.y >= 2019].groupby(["eff", "ann"], dropna=False): print(e, a, "|", " ".join(("+" if r.side == "add" else "-") + r.t + ("" if r.n >= 0 else "?") + ("d" if r.deal else "") for r in g.itertuples()), "|", ",".join(sorted(set(g.kind))))

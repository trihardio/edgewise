import json, pandas as pd, numpy as np, ix
m = ix.load_long(); D = m["C"].index; print(D[0], D[-1], m["C"].shape)
sp = json.load(open(ix.ROOT / "data/results/research/idx_round13/w3_events/splits.json"))
e = pd.DataFrame([(s.split(":")[1], pd.Timestamp(d), r) for s, v in sp.items() for d, r in v], columns=["code", "d", "r"]); e = e[(e.d < D[-1]) & (e.d > D[60])]
e["i"] = D.searchsorted(e.d); print(len(e), (e.r >= 1.8).sum(), ((e.r > 1) & (e.r < 1.8)).sum(), (e.r < 1).sum(), e.d.dt.year.value_counts().sort_index().to_dict())
for n, q in (("split", e[e.r >= 1.8]), ("bonus/rights", e[(e.r > 1) & (e.r < 1.8)]), ("reverse", e[e.r < 1])):
    for off in (-21, -16, -11, -6, -1, 0, 20):
        z = q[(q.i + off >= 0) & (q.i + off < len(D))]; s = ix.study(m, pd.DataFrame(dict(code=z.code, t=D[z.i + off] + pd.Timedelta(hours=18))), minval=3e8); ix.show(f"{n} buy after ex{off:+d}", s)
        if n == "split" and off == -11: f = s[s.fill]; print("   by year 10d:", (f.r10 * 100).groupby(f.d.dt.year).agg(["mean", "count"]).round(1).T.to_dict("list"))

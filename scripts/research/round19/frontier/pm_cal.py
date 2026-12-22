import pandas as pd, numpy as np, sys
r = pd.read_parquet("data/pm_rows.parquet"); r["y"] = r.end.dt.year; r["kind"] = np.where(r.sport, "sport", "other")
b = [0, .02, .05, .1, .2, .35, .5, .65, .8, .9, .95, .98, 1.001]
print("edge of holding the FIRST outcome, cents: win rate minus fill price (events counted once: t by event)")
for kind in ("other", "sport"):
    for H in (30, 14, 7, 3, 1):
        x = r[(r.kind == kind) & (r.H == H)].copy(); x["e"] = x.win - x.p1; line = []
        for lo, hi in zip(b, b[1:]):
            z = x[(x.p0 >= lo) & (x.p0 < hi)]; g = z.groupby("ev").e.mean()
            line.append(f"{z.e.mean() * 100:5.1f}({g.mean() / g.std() * len(g) ** .5:4.1f},{len(g)})" if len(g) > 25 else "    -     ")
        print(f"{kind} {H:2d}d", " ".join(line))

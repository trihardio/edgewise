"""The night book sold at the real opening auction instead of the bar's open (picks and ticks of auction5.py)."""
import glob, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; z = pd.concat([pd.read_parquet(f) for f in glob.glob(str(D / "auction5/part_*.parquet"))]).reset_index(drop=True); w = z[z.s < 4]; v = w.groupby(["d", "ls", "s", "price"], as_index=False)["size"].sum(); i = v.loc[v.groupby(["d", "ls"])["size"].idxmax()].set_index(["d", "ls"]); f = z.sort_values("s").groupby(["d", "ls"]).agg(first=("price", "first")); f["x"] = i.price
p = pd.read_parquet(D / "picks_auction5.parquet").merge(f.reset_index(), on=["d", "ls"], how="left").merge(pd.read_parquet(D / "panel.parquet", columns=["sym", "d", "o", "gap", "adv"], filters=[("d", ">=", pd.Timestamp(2022, 1, 5)), ("adv", ">=", 5e7)]), on=["sym", "d"]); p = p[p.d.isin(p.groupby("d").x.count().loc[lambda x: x >= 6].index)]
r = p["first"] / p.o; sc = r.where((r - 1).abs() > .03, 1.0); p["fr"] = (p.x / sc / p.o).fillna(1); p["x1"] = p.xg + (1 + p.gap) * (p.fr - 1); g = lambda z: f"{z.mean() * 1e4:6.1f} t{z.mean() / z.std() * len(z) ** .5:5.1f} SR{z.mean() / z.std() * 252 ** .5:5.1f}"
for nm, q in (("$50m+", p), ("$300m+", p[p.adv >= 3e8])):
    for sd, t in ((1, "long"), (-1, "short")): u = q[q.side == sd]; a, b = (sd * u.xg).groupby(u.d).mean(), (sd * u.x1).groupby(u.d).mean(); print(nm, t, "nights", len(a), "gross bps, bar's open", g(a), "| real auction", g(b), "| difference", g(b - a), "| more than 20 bps apart", round(((u.fr - 1).abs() > .002).mean(), 2))

"""Both models side by side: k lowest a day at $100m+ and $300m+, no name under the uptick rule (fell 10% yesterday), gross and hedged with SPY."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
a = pd.read_parquet(D / "pred2.parquet"); a = a.merge(pd.read_parquet(D / "pred_open.parquet", columns=["sym", "d", "pr"]), on=["sym", "d"], how="left"); a = a[~(a.plow <= -.10)]; a["pb"] = a.pu * a.atr; a["y"] = a.d.dt.year; R = {}
for mn in (1e8, 3e8):
    u = a[a.adv >= mn]
    for s in ("pr", "pu", "pb"):
        rk = u.groupby("d")[s].rank(method="first")
        for k in (5, 10, 20):
            v = u[rk <= k]; g = -v.groupby("d").oc.mean(); iv = (-v.oc / v.atr).groupby(v.d).sum() / (1 / v.atr).groupby(v.d).sum()
            for w, z in (("eq", g), ("iv", iv)): R[f"{mn:.0e}|{s}|{k}|{w}"] = {**(z.groupby(z.index.year).mean() * 1e4).round(0).to_dict(), "bps": z.mean() * 1e4, "sd": z.std() * 1e4, "SR": z.mean() / z.std() * 252 ** .5, "SRnet12": (z.mean() - .0012) / z.std() * 252 ** .5}
t = pd.DataFrame(R).T; t.to_csv(D / "cmp.csv"); print(t.round(1).to_string())

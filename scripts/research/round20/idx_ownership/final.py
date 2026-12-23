"""Foreign Tide Leaders, the survivor: the rolling chain that is claimed, the fixed rule that would trade, and today's reading. Needs panel.py and g1.py (4 parts) run first."""
import numpy as np, pandas as pd, panel, lib
from t1 import *
R = pd.concat([pd.read_parquet(panel.D / f"g1_{i}.parquet") for i in range(4)], axis=1).astype(float).fillna(0)
def chain(R, src, y0=2022, k=5):
    out = []
    for y in range(y0, 2027):
        h = R.loc[:f"{y-1}-12-31"]; t = (h.mean() / h.std()).nlargest(k).index; out.append(src.loc[str(y), t].mean(axis=1)); print(y, list(t))
    return pd.concat(out)
def sm(nm, r):
    s = lib.stat(r); y = s["yr"]; best = max(y, key=y.get); w = r[r.index.year != best]; print(nm, {k: v for k, v in s.items()}, "without", best, lib.stat(w)["cagr"], "| flat days", round((r == 0).mean(), 2)); return s
one = R[[c for c in R if c.endswith("|1")]].rename(columns=lambda c: c[:-2]); two = R[[c for c in R if c.endswith("|2")]].rename(columns=lambda c: c[:-2])
c1 = chain(one, one); c2 = chain(one, two); sm("rolling chain 1x", c1); sm("rolling chain 2x cost", c2)
F, M, u = ingredients(); S = F * M; g = tide > .6; f1, t, to = lib.book(m, S, n=10, every=20, start="2020-08-03", gate=g); sm("fixed rule 2020-26", f1); sm("fixed rule 2022-26", f1["2022":]); print("trades", len(t), "win", round(float((t.ret > 0).mean() * 100)), "avg %", round(float(t.ret.mean() * 100), 1))
off = pd.concat([lib.book(m, S, n=10, every=20, start="2020-08-03", gate=g, off=o)[0] for o in (0, 5, 10, 15)], axis=1).mean(axis=1); sm("fixed rule, 4 start days averaged", off)
for nm, r in (("foreign_tide_rolling", c1), ("foreign_tide_fixed", off)): r.rename("ret").rename_axis("date").to_csv(panel.H / f"returns_{nm}.csv")
i = S.index[-1]; q = S.loc[i].dropna().sort_values(ascending=False).head(10); print("today", i.date(), "tide", round(float(tide.iloc[-1]), 2), "->", "invested" if g.iloc[-1] else "cash", "| first ten if it turns on:", list(q.index))

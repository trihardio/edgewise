"""Reads data/rerank.parquet: picks by real gap against picks by the 09:27 price, on the days where 20 candidates a side were downloaded."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; o = pd.read_parquet(D / "rerank.parquet"); o = o[(o.adv >= 1e8) & (o.oc.abs() < .8)].reset_index(drop=True); n = o.groupby("d").sym.transform("size"); o = o[n >= 30]
g = lambda z: f"{z.mean() * 1e4:6.1f} bps t{z.mean() / z.std() * len(z) ** .5:5.1f} SR{z.mean() / z.std() * 252 ** .5:5.1f}"; print("days", o.d.nunique(), "candidates a day", round(len(o) / o.d.nunique(), 1), "with a pre-market trade", round(o.e.notna().mean(), 2), "| gap error sd in ATR", round(((1 / o.e - 1) / o.atr).clip(-1, 1).std(), 3))
for nm, u in (("all candidates (no pre-market trade: real gap kept)", o), ("only names with a pre-market trade", o[o.e.notna()].reset_index(drop=True))):
    print(nm)
    for k in (3, 5, 7):
        for t, c in (("real gap ", "0"), ("09:27 gap", "1")):
            r = u.groupby("d")["a" + c].rank(pct=True) + u.groupby("d")["b" + c].rank(pct=True); s = u[~(u.plow <= -.10) & (u.gap > -.08)]; S = s[r[s.index].groupby(s.d).rank(method="first") <= k]; L = u[r.groupby(u.d).rank(method="first", ascending=False) <= k]; a, b = -S.groupby("d").oc.mean(), L.groupby("d").oc.mean(); print(f"  {k}+{k} {t} short {g(a)} | long {g(b)} | both {g((a + b).dropna())}")

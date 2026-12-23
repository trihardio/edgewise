"""Data checks for the whale ratios: archive against live API, stale values, gaps by year; and the chain where only the side is chosen."""
import json

import numpy as np
import pandas as pd

from b3_whale import A, P, mask
from ev import D
from stats import ex_best, st, yr

a = pd.read_parquet(D / "dec_ratio.parquet")
a["day"] = (a.t - pd.Timedelta("1D")).dt.normalize()  # the API's 00:00 value is the end of the day before
for c in ("ttp", "tta", "ls"):
    x = a[a.col == c].drop_duplicates(["day", "sym"]).pivot(index="day", columns="sym", values="v")
    y = np.exp(A[f"{c}_last"]).reindex(index=x.index, columns=x.columns)
    d = (x / y - 1).abs().stack()
    print(c, "archive against live API: values", len(d), "median gap %.3f%%, over 2%% off: %.3f" % (d.median() * 100, (d > .02).mean()))
for c in ("ttp_last", "tta_last", "ls_last"):
    x = A[c].where(mask)
    s = (A[c].diff() == 0).where(mask & x.notna())
    print(c, "unchanged from the day before by year", s.stack().groupby(lambda i: i[0].year).mean().round(3).to_dict(), "missing", (1 - x.notna().sum(axis=1) / mask.sum(axis=1)).groupby(x.index.year).mean().round(3).to_dict())
V = pd.read_parquet(D / "whale3_versions.parquet").astype(float)
V2 = pd.read_parquet(D / "whale3_versions2x.parquet").astype(float)
F, G = ([k for k in V if k.endswith(s)] for s in ("follow", "fade"))
r, r2, w = [], [], []
for s in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
    h = V[V.index < s]
    k = F if h[F].mean(axis=1).mean() > h[G].mean(axis=1).mean() else G
    i = (V.index >= s) & (V.index < s + pd.DateOffset(months=6))
    r.append(V.loc[i, k].mean(axis=1))
    r2.append(V2.loc[i, k].mean(axis=1))
r, r2 = pd.concat(r), pd.concat(r2)
print("chain, only the side chosen:", st(r), yr(r), "| 2x", st(r2), "| without best year", ex_best(r))
r.rename("ret").rename_axis("date").to_csv(D / "whale_chain_side.csv")
for k in (5, 20):
    x = pd.read_csv(D / f"whale3_roll{k}.csv", index_col=0, parse_dates=True).ret
    print("rolling", k, st(x), "without best year", ex_best(x), "weekly t %.1f" % (lambda w: w.mean() / w.std() * len(w) ** .5)((1 + x).resample("W").prod() - 1))
m = V[F].mean(axis=1)
print("before October 2025", st(m[m.index < "2025-10-01"]), "after", st(m[m.index >= "2025-10-01"]))

"""Big Money Lean: the return file, yearly table, luck, leverage. Uses the versions written by b3_whale.py."""
import numpy as np
import pandas as pd

from ev import D
from stats import ex_best, st, yr

V = pd.read_parquet(D / "whale3_versions.parquet").astype(float)
V2 = pd.read_parquet(D / "whale3_versions2x.parquet").astype(float)


def chain(cols, k, X=V):
    r = []
    for s in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        h = V.loc[V.index < s, cols]
        b = (h.mean() / h.std()).nlargest(k).index
        r.append(X.loc[(X.index >= s) & (X.index < s + pd.DateOffset(months=6)), b].mean(axis=1))
    return pd.concat(r)


ALL = list(V)
lean = [c for c in V if c.startswith("lean")]
size = [c for c in V if c.startswith("size")]
for nm, cols in (("all facts", ALL), ("lean only (Rassam's idea)", lean), ("size only", size)):
    for k in (1, 5, 20, 50):
        r, r2 = chain(cols, k), chain(cols, k, V2)
        print(f"{nm:26s} best {k:2d} of {len(cols)}", st(r), yr(r), "| 2x", st(r2)["cagr"], "| no best year", ex_best(r))
r = chain(ALL, 20)
r.rename("ret").rename_axis("date").to_csv(D / "returns_lean_binance_chain.csv")
av = V[[c for c in V if c.endswith("follow")]].mean(axis=1)
av.rename("ret").rename_axis("date").to_csv(D / "returns_lean_binance_average.csv")
rng = np.random.default_rng(0)
for nm, x in (("chain", r), ("average", av)):
    z = x.to_numpy()
    for lev in (1, 2, 3):
        half = []
        for _ in range(2000):  # one year ahead, 10-day blocks; borrowing is inside perp funding
            i = (rng.integers(0, len(z) - 10, 37)[:, None] + np.arange(10)).ravel()[:365]
            half.append((np.cumprod(1 + lev * z[i])).min() < .5)
        print(nm, lev, "x", st(x * lev), "chance of losing half within a year %.3f" % np.mean(half))
print("t weekly", {nm: round((lambda w: w.mean() / w.std() * len(w) ** .5)((1 + x).resample("W").prod() - 1), 1) for nm, x in (("chain", r), ("average", av))}, "3-day periods", len(r) // 3)
print("last weeks", {str(k.date()): round(v * 100, 1) for k, v in ((1 + r["2026-11":]).resample("W").prod() - 1).items()})

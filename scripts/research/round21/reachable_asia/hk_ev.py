"""Hong Kong buybacks: return after a report is public (buy at the close of the day after the report), against all companies of the file trading that day."""
import numpy as np, pandas as pd, urllib.parse
from pathlib import Path
H = Path(__file__).resolve().parent; d = pd.read_parquet(H / "data/hkbb.parquet"); d = d[(d.cur == "HKD") & (d.code < 10000) & (d.type.str.contains("ORD|H SH", regex=True))]
g = d.groupby(["code", "file"]).agg(paid=("paid", "sum"), pct=("pct_ytd", "max")).reset_index().sort_values(["code", "file"])
have = {c: H / "data/yh" / f"{c:04d}.HK.parquet" for c in g.code.unique()}; miss = [c for c in have if not have[c].exists()]
first = g.groupby("code").file.min().dt.year; m = first.index.isin(miss); print("codes", len(have), "without a price at Yahoo", len(miss), "by first year", pd.crosstab(first, m).apply(lambda r: f"{r[True]}/{r.sum()}", axis=1).to_dict())
P, V = {}, {}
for c, f in have.items():
    if f.exists():
        x = pd.read_parquet(f, columns=["close", "adj", "volume"]); x = x[(x.close > 0)]; j = x.adj.pct_change(); x.loc[(j > 3) | (j < -.85), "adj"] = np.nan; P[c] = x.adj; V[c] = x.close * x.volume
P = pd.DataFrame(P).sort_index().astype("float32"); V = pd.DataFrame(V).reindex(P.index).astype("float32"); P = P[P.notna().sum(axis=1) > 100]; V = V.reindex(P.index); liq = V.rolling(60, 20).median().shift(1); lp = np.log(P.ffill(limit=10)); ix = P.index
g["gap"] = g.groupby("code").file.diff().dt.days; g["n20"] = [((g.file.values[i] - g.file.values[max(0, i - 25):i][g.code.values[max(0, i - 25):i] == g.code.values[i]]) <= np.timedelta64(28, "D")).sum() for i in range(len(g))]
g = g[g.code.isin(P.columns)]; k = ix.searchsorted(g.file, side="right"); g = g[k < len(ix) - 1]; g["t"] = k[k < len(ix) - 1]; cj = pd.Series(range(P.shape[1]), index=P.columns); g["j"] = cj[g.code].values
L, Q = lp.to_numpy(), liq.to_numpy(); g["liq"] = Q[g.t, g.j]; g["x"] = g.paid / g.liq; g["ret60"] = L[g.t, g.j] - L[np.maximum(g.t - 60, 0), g.j]; g = g[g.liq > 1e6]; ok = Q > 1e6
for h in (5, 20, 60, 120):
    f = np.full_like(L, np.nan); f[:-h] = np.expm1(L[h:] - L[:-h]); mk = np.array([np.nanmean(np.clip(np.where(o, r, np.nan), -1, 3)) for r, o in zip(f, ok)]); g[f"r{h}"] = f[g.t, g.j]; g[f"e{h}"] = g[f"r{h}"] - mk[g.t]
g["y"] = g.file.dt.year; print("events", len(g)); cells = {"any day": g.y > 0, "first in 90 days": (g.gap > 90) | g.gap.isna(), "first in a year": (g.gap > 365) | g.gap.isna(), "money > 10% of a day": g.x > .1, "money > 25% of a day": g.x > .25, "10+ days in 28": g.n20 >= 10, "after a 20% fall": g.ret60 < -.2, "after a 20% rise": g.ret60 > .2, "first + big + fell": ((g.gap > 90) | g.gap.isna()) & (g.x > .1) & (g.ret60 < -.1)}
for n, c in cells.items():
    s = g[c]; o = []
    for h in (20, 60, 120):
        q = s.dropna(subset=[f"e{h}"]); wk = q.groupby(q.file.dt.to_period("Q"))[f"e{h}"].mean(); o.append(f"{h}d {100 * q[f'e{h}'].mean():5.1f} (t {wk.mean() / wk.std() * len(wk)**.5:4.1f}; " + " ".join(f"{100 * q[(q.y >= a) & (q.y <= b)][f'e{h}'].mean():.1f}" for a, b in ((2008, 2015), (2016, 2020), (2021, 2026))) + ")")
    print(f"{n:22s} n {len(s):6d}", " | ".join(o))
open(H / "data/trials_count.txt", "a").write("hk events 36\n")

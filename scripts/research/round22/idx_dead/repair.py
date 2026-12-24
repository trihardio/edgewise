"""Writes the repaired raw price cache (same files and columns as round14/w1_idx_bear/cache) into data/mirror/new: the old Yahoo rows plus 114 names the exchange listed in January 2020
that Yahoo had dropped. Split jumps the source left in are taken out; dividends are unknown for these names and count as zero."""
import pathlib, numpy as np, pandas as pd
D = pathlib.Path("scripts/research/round22/idx_dead/data"); W = pathlib.Path("scripts/research/round14/w1_idx_bear/cache"); O = D / "mirror/new/scripts/research/round14/w1_idx_bear/cache"
n = pd.read_parquet(D / "need.parquet"); k = pd.read_parquet(D / "kaggle.parquet"); k = k[k.code.isin(n.index) & (k.close > 0)].sort_values(["code", "day"])
y = pd.read_parquet(W / "panel.parquet"); k = k[~("IDX:" + k.code).isin(set(y.sym))]                      # three of the 117 were listed in January 2020 and are complete already
k = k[~((k.code == "IBFN") & k.day.isin(pd.to_datetime(["2018-05-02", "2018-05-04"]))) & ~((k.code == "SKYB") & (k.day == "2012-08-29"))]     # bars at five to seven times the price on both sides
SPLIT = {("HITS", "2007-09-13"), ("UNIT", "2004-07-21")}                                                # the other jumps are real: tick sizes of the time, or reopenings
out, log = [], []
for c, q in k.groupby("code"):
    q = q[(q.volume > 0) | (q.day >= "2020-01-01")].reset_index(drop=True); r = (q.close / q.close.shift(1)).to_numpy()
    f = np.ones(len(q)); bad = [i for i in range(1, len(q)) if (c, f"{q.day[i]:%Y-%m-%d}") in SPLIT]
    for i in bad: f[:i] *= r[i]; log.append(f"{c} {q.day[i]:%y%m%d} x{r[i]:.2f}")                      # history before the jump moves to the new basis
    for x in ("open", "high", "low", "close"): q[x] = q[x] * f
    for x in ("open",): q[x] = q[x].where(q[x] > 0, q.close)
    q["high"] = q[["high", "close", "open"]].max(axis=1); q["low"] = q[["low", "close", "open"]].where(q[["low", "close", "open"]] > 0).min(axis=1); q["volume"] = q.volume / f; out.append(q)
k = pd.concat(out); k["sym"] = "IDX:" + k.code; k["day"] = k.day.astype("datetime64[ms]"); print("rebased", len(log), log)
assert not set(k.sym) & set(y.sym); a = pd.concat([y, k[list(y.columns)]], ignore_index=True); a.to_parquet(O / "panel.tmp", index=False); (O / "panel.tmp").rename(O / "panel.parquet"); print("panel", len(y), "->", len(a), "names", y.sym.nunique(), "->", a.sym.nunique())
d = pd.read_parquet(W / "divs.parquet"); e = k[["day", "close", "sym"]].rename(columns={"close": "close_raw"}).assign(dividend=0.); a = pd.concat([d, e[list(d.columns)]], ignore_index=True); a.to_parquet(O / "divs.tmp", index=False); (O / "divs.tmp").rename(O / "divs.parquet"); print("divs", len(d), "->", len(a))
# the exchange file in both mirrors ends where the old tables end, so old and new differ only in the repaired names
for v in ("old", "new"):
    f = D / f"mirror/{v}/data/cache/brief/idx_official.parquet"; x = pd.read_parquet(f); x = x[pd.to_datetime(x.date) <= "2026-12-21"]; x.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").rename(f); print(v, "exchange file to", x.date.max())

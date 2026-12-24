"""Minute grid of the picked stock-days, then: is the open a real fill, and how much of open-to-close is left at 09:31, 09:35 ... 12:00. -> data/grid.npz + printed tables"""
import numpy as np, pandas as pd, glob, sys
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume", "d", "ls"]) for f in sorted(glob.glob(str(D / "min/part_*.parquet")))])
et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = (et.dt.hour * 60 + et.dt.minute - 560).astype("int32"); m = m[(m.k >= 0) & (m.k < 400)]
p = pd.read_parquet(D / "picks_all.parquet"); pr = pd.read_parquet(D / "pred_open.parquet", filters=[("d", ">=", pd.Timestamp(2017, 1, 1))])
e = m[["d", "ls"]].drop_duplicates().merge(p[["d", "ls", "sym", "tag"]], on=["d", "ls"]).merge(pr, on=["d", "sym"]).reset_index(drop=True); e["i"] = e.index
m = m.merge(e[["d", "ls", "i"]], on=["d", "ls"]); N = len(e); G = {}
for c in ("open", "high", "low", "close", "volume"): a = np.full((N, 400), np.nan, "float32"); a[m.i.values, m.k.values] = m[c].values; G[c[0]] = a
G["v"] = np.nan_to_num(G["v"]); real = ~np.isnan(G["c"]); C = pd.DataFrame(G["c"]).ffill(axis=1).values.astype("float32"); pc_ = np.concatenate([np.full((N, 1), np.nan, "float32"), C[:, :-1]], 1)
for c in "ohl": G[c] = np.where(real, G[c], pc_)
G["c"] = C; f = np.load(D / "fut.npz"); ix = pd.Series(range(len(f["ES_d"])), index=pd.to_datetime(f["ES_d"])).reindex(e.d).values; ok = ~np.isnan(ix); ii = np.nan_to_num(ix).astype(int)
for s in ("ES", "NQ"): G[s + "o"] = np.where(ok[:, None], f[s + "_o"][ii], np.nan).astype("float32"); G[s + "c"] = np.where(ok[:, None], f[s + "_c"][ii], np.nan).astype("float32")
last = np.where(real[:, 10:].any(1), 399 - real[:, 10:][:, ::-1].argmax(1), -1); e["last"] = last; first = 10 + real[:, 10:].argmax(1); e["first"] = first
sc = G["c"][np.arange(N), 399] / e.c.values; e["sc"] = sc; e["bad"] = (np.abs(sc / np.round(sc, 1) - 1) > 9) | (last < 100)
np.savez(D / "grid.npz", real=real, **G); e.to_parquet(D / "grid_ev.parquet")
r = np.arange(N); cl = G["c"][:, 399]; so = G["o"][r, first]; early = last < 330
def T(s, d): s = s[np.isfinite(s)]; d = d[s.index]; mu = s.mean(); g = (s - mu).groupby(d).sum(); return f"{mu * 1e4:7.1f} (t{mu / (np.sqrt((g ** 2).sum()) / len(s)):5.1f})"
print("events", N, "days", e.d.nunique())
S = e.tag.str.contains; e["sdy"] = e.sday
for nm, q in [("S $100m+ shorts", S("S")), ("H $10-100m", S("H")), ("L longs", S("L")), ("P gap up", S("P") & (e.xg > 0)), ("P gap dn", S("P") & (e.xg < 0)), ("U model2 shorts", S("U"))]:
    q = q & (e.oc.abs() < .6); a = [("Yahoo o>c", e.oc)]
    a.append(("LSE first>c", pd.Series(cl / so - 1 - e.sday.values)))
    for t in (11, 12, 15, 20, 25, 40, 70, 100, 160, 220, 280, 340): a.append((f"{(560 + t) // 60}:{(560 + t) % 60:02d}", pd.Series(cl / G["o"][:, t] - 1 - (G["ESc"][:, 399] / G["ESo"][:, t] - 1))))
    print(f"\n{nm} n={q.sum()}"); print(" | ".join(f"{k} {T(v[q], e.d)}" for k, v in a))
    x = (so / sc / e.o.values - 1)[q] * 1e4; print("LSE first price against Yahoo open, bps: median", round(np.nanmedian(x), 1), "median|.|", round(np.nanmedian(np.abs(x)), 1), "mean", round(np.nanmean(np.clip(x, -500, 500)), 1))

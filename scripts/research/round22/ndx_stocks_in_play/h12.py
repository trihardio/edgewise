"""H1 (overnight results, first five minutes confirm the gap: follow to the close) and H2 (no filing, same first minutes: fade), on stock-days not seen when the idea came up."""
import glob, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; q = pd.read_parquet(D / "picks4.parquet"); q = q[q.tag.isin(["E", "N"])][["d", "ls", "sym", "tag"]]
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "close", "volume", "d", "ls"]).merge(q[["d", "ls"]], on=["d", "ls"]) for f in glob.glob(str(D / "min/part_*.parquet"))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = et.dt.hour * 60 + et.dt.minute - 570; m = m[(m.k >= 0) & (m.k <= 60)].sort_values(["d", "ls", "k"])
g = m.groupby(["d", "ls"]); e = g.agg(lo=("open", "first"), k0=("k", "first")).reset_index()
for t in (1, 5, 15, 30): e = e.merge(m[m.k >= t].groupby(["d", "ls"]).open.first().rename(f"p{t}").reset_index(), on=["d", "ls"], how="left")
v = m[m.k < 5].assign(x=lambda z: z.close * z.volume).groupby(["d", "ls"]).x.sum().rename("v5").reset_index()
p = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "o", "h", "l", "c", "xg", "ga", "atr", "adv", "sday", "raw"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 5e7)]); e = e.merge(v, on=["d", "ls"], how="left").merge(q, on=["d", "ls"]).merge(p, on=["sym", "d"]); e = e[(e.k0 <= 2) & ((e.lo / e.o - 1).abs() < .02)].reset_index(drop=True)
f = np.load(D / "fut.npz"); ix = pd.Series(range(len(f["ES_d"])), index=pd.to_datetime(f["ES_d"])).reindex(e.d).values; ok = ~np.isnan(ix); ii = np.nan_to_num(ix).astype(int); s = np.sign(e.xg); e["ov"] = e.v5 / e.adv; yr = e.d.dt.year
def st(r, d): r = r[np.isfinite(r)]; mu = r.mean(); gg = (r - mu).groupby(d[r.index]).sum(); y = r.groupby(yr[r.index]).mean(); return f"{mu * 1e4:7.1f} bps t{mu / (np.sqrt((gg ** 2).sum()) / len(r)):5.1f} n{len(r):5d} win {(r > 0).mean() * 100:.0f}% years up {(y > 0).sum()}/{len(y)}"
print("events", e.tag.value_counts().to_dict())
for tag, nm in (("E", "H1 results overnight"), ("N", "H2 no filing")):
    for t in (1, 5, 15, 30):
        mk = np.where(ok, f["ES_c"][ii, 399] / f["ES_o"][ii, 10 + t] - 1, np.nan); r = s * (e.c / e[f"p{t}"] - 1 - mk); a = s * (e[f"p{t}"] / e.lo - 1) > 0; b = e.tag == tag
        print(f"{nm} 09:{30 + t if t < 30 else '60'} gap confirmed  {st(r[b & a], e.d)} | not confirmed {st(r[b & ~a], e.d)}")
    t = 5; mk = np.where(ok, f["ES_c"][ii, 399] / f["ES_o"][ii, 10 + t] - 1, np.nan); r = s * (e.c / e.p5 - 1 - mk); a = s * (e.p5 / e.lo - 1) > 0; b = e.tag == tag
    for w, z in {"up gap": s > 0, "down gap": s < 0, "gap 1-2 ATR": e.ga.abs() < 2, "gap 2+ ATR": e.ga.abs() >= 2, "heavy first 5 min": e.ov > e.ov[b].median(), "light": e.ov <= e.ov[b].median()}.items(): print(f"   {w:18s} confirmed {st(r[b & a & z], e.d)} | not {st(r[b & ~a & z], e.d)}")

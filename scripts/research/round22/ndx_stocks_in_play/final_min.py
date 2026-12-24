"""Everything the minutes say about the day book: entry late, exit early, the last minutes before the open, by year. Reads data/min and data/rerank.parquet."""
import glob, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "close", "d", "ls"]) for f in glob.glob(str(D / "min/part_*.parquet"))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = et.dt.hour * 60 + et.dt.minute - 570; m = m[m.k <= 60].sort_values(["d", "ls", "k"])
r = m[m.k >= 0]; e = r.groupby(["d", "ls"]).agg(lo=("open", "first"), k0=("k", "first")).reset_index()
for t in (1, 2, 5, 10, 15, 30, 59): e = e.merge(r[r.k >= t].groupby(["d", "ls"]).open.first().rename(f"p{t}").reset_index(), on=["d", "ls"], how="left")
e = e.merge(m[(m.k < 0) & (m.k >= -10) & (m.k <= -3)].groupby(["d", "ls"]).close.last().rename("pm").reset_index(), on=["d", "ls"], how="left")
p = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "pu", "o", "c", "xg", "sgap", "atr", "adv", "plow", "sday", "er", "k8"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 5e7)]).assign(gap=lambda t: t.xg + t.sgap).merge(pd.read_parquet(D / "pred4.parquet", columns=["sym", "d", "gu"]), on=["sym", "d"]); p["ls"] = p.sym.str.replace("-", ".", regex=False)
f = np.load(D / "fut.npz"); F = pd.DataFrame({"d": pd.to_datetime(f["ES_d"]), "f27": f["ES_c"][:, 7] / f["ES_o"][:, 10], "fc": f["ES_c"][:, 399] / f["ES_o"][:, 10], **{f"f{t}": f["ES_o"][:, 10 + t] / f["ES_o"][:, 10] for t in (1, 2, 5, 10, 15, 30, 59)}})
p = p[p.adv >= 1e8].reset_index(drop=True); s = p[~(p.plow <= -.10) & (p.gap > -.08)]; p["us"] = s.groupby("d").pu.rank(method="first"); p["vs"] = p.groupby("d").pu.rank(method="first", ascending=False); e = e.merge(p, on=["d", "ls"]).merge(F, on="d", how="left"); e = e[(e.k0 <= 2) & ((e.lo / e.o - 1).abs() < .02)].reset_index(drop=True)
g = lambda z: f"{z.mean() * 1e4:6.1f} t{z.mean() / z.std() * len(z) ** .5:5.1f} SR{z.mean() / z.std() * 252 ** .5:5.1f}"; yr = e.d.dt.year; print("days", e.d.nunique(), "events", len(e))
for k in (5, 7):
    S, L = e.us <= k, e.vs <= k; print(f"\n{k} a side, $100m+, day means, against ES, gross"); base = {}
    for nm, a, b in [("open to close", "o", "c")] + [(f"09:{30 + t} to close", f"p{t}", "c") for t in (1, 2, 5, 10, 15)] + [("10:00 to close", "p30", "c")] + [(f"open to 09:{30 + t}", "o", f"p{t}") for t in (1, 2, 5, 10, 15)] + [("open to 10:00", "o", "p30"), ("open to 10:29", "o", "p59")]:
        w = lambda c: 1.0 if c == "o" else e.fc if c == "c" else e["f" + c[1:]]; x = (e[b] / e[a] - 1 - (w(b) / w(a) - 1)).clip(-.6, .6); z1, z2 = -x[S].groupby(e.d).mean(), x[L].groupby(e.d).mean(); print(f"  {nm:16s} short {g(z1)} | long {g(z2)} | both {g((z1 + z2).dropna())}")
x = (e.c / e.o - 1 - (e.fc - 1)); print("\nby year, 7 a side, open to 10:00 short", (-(e.p30 / e.o - e.f30))[e.us <= 7].groupby(yr).mean().mul(1e4).round(0).astype(int).tolist(), "long", (e.p30 / e.o - e.f30)[e.vs <= 7].groupby(yr).mean().mul(1e4).round(0).astype(int).tolist())
# does the last stretch before the open snap back harder than the gap itself?
q = e[e.pm.notna() & ((e.pm / e.lo - 1).abs() < .1)].copy(); q["a27"] = ((1 + q.gap) * q.pm / q.lo - 1 - ((1 + q.sgap) * q.f27 - 1)) / q.atr; q["last"] = q.xg / q.atr - q.a27; Y = ((q.c / q.o - q.fc) / q.atr).clip(-3, 3)
for nm, z in {"all": q.index == q.index, "no filing": (q.k8 == 0)}.items():
    w = q[z & Y.notna()]; X = np.column_stack([np.ones(len(w)), w.a27.clip(-3, 3), w["last"].clip(-1, 1)]); y = Y[w.index].values; b = np.linalg.solve(X.T @ X, X.T @ y); u = y - X @ b; G = pd.DataFrame(X * u[:, None]).groupby(w.d.values).sum().values; V = np.linalg.inv(X.T @ X); se = np.sqrt(np.diag(V @ (G.T @ G) @ V)); print(f"open-to-close (ATR) on gap at 09:27 {b[1]:.3f} (t {b[1] / se[1]:.1f}) and on the move 09:27 to open {b[2]:.3f} (t {b[2] / se[2]:.1f}), {nm}, n {len(w)}")

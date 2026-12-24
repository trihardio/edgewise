"""Is the open a stray print? Model picks by listing venue: daily result, place of the Yahoo open inside LSE's first minute, and what is left from 09:31."""
import numpy as np, pandas as pd, glob
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
n = pd.read_csv(D / "nasdaqlisted.txt", sep="|"); t = pd.read_csv(D / "otherlisted.txt", sep="|"); V = {**dict(zip(t["ACT Symbol"].str.replace(".", "-"), t.Exchange)), **{s: "Q" for s in n.Symbol.dropna()}}
a = pd.read_parquet(D / "pred3.parquet"); a = a[(a.adv >= 1e8) & (a.oc.abs() < .8)]; a["ex"] = a.sym.map(V).fillna("gone"); g = lambda z: f"{z.mean() * 1e4:6.1f} bps SR {z.mean() / z.std() * 252 ** .5:5.2f}"
print(a.groupby("ex").size().to_dict())
for ex in ("Q", "N"):
    u = a[a.ex == ex]; s = u[~(u.plow <= -.10)]
    for m in ("pun", "puc"): S = -s[s.groupby("d")[m].rank(method="first") <= 5].groupby("d").oc.mean(); L = u[u.groupby("d")[m].rank(method="first", ascending=False) <= 5].groupby("d").oc.mean(); print(ex, m, "short", g(S), "| long", g(L), "| both", g(S + L), "| by year", ((S + L).groupby(S.index.year).mean() * 1e4).round(0).astype(int).tolist())
m = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume", "trades", "d", "ls"]) for f in glob.glob(str(D / "min/part_*.parquet"))]); et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["k"] = et.dt.hour * 60 + et.dt.minute - 570
f = m[m.k == 0].drop(columns=["time", "k"]).merge(m[m.k == 1][["d", "ls", "open"]].rename(columns={"open": "o1"}), on=["d", "ls"]).merge(m[m.k == 30][["d", "ls", "open"]].rename(columns={"open": "o30"}), on=["d", "ls"])
p = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "pu", "o", "adv", "plow", "atr"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1)), ("adv", ">=", 1e8)]).reset_index(drop=True); p["ls"] = p.sym.str.replace("-", ".", regex=False); p["us"] = p[~(p.plow <= -.10)].groupby("d").pu.rank(method="first"); p["vs"] = p.groupby("d").pu.rank(method="first", ascending=False)
f = f.merge(p, on=["d", "ls"]); q = f.open / f.o; f = f[(q - 1).abs() < .05]; f["ex"] = f.sym.map(V).fillna("gone"); f["pos"] = ((f.o - f.low) / (f.high - f.low)).clip(-1, 2); f["dv"] = (f.o / f.open - 1) * 1e4; f["out"] = (f.o > f.high * 1.0002) | (f.o < f.low * .9998)
for nm, z, sd in (("short picks", f[f.us <= 7], -1), ("long picks", f[f.vs <= 7], 1), ("others", f[(f.us > 20) & (f.vs > 20)], 1)):
    for ex in ("Q", "N"):
        w = z[z.ex == ex]
        if len(w) > 30: print(f"{nm} {ex} n={len(w)} Yahoo-LSE open bps mean {w.dv.mean():.1f} median {w.dv.median():.1f} |.| {w.dv.abs().median():.1f}; place in first minute {w.pos.mean():.2f}; outside it {w.out.mean() * 100:.0f}%; {'short' if sd < 0 else 'long'} gain: Yahoo open to 09:31 {sd * (w.o1 / w.o - 1).mean() * 1e4:.1f}, LSE open to 09:31 {sd * (w.o1 / w.open - 1).mean() * 1e4:.1f}, 09:31 to 10:00 {sd * (w.o30 / w.o1 - 1).mean() * 1e4:.1f}")

"""Schemas, and the reports of dead companies lost at each step of the Filing Drift table."""
import numpy as np, pandas as pd, duckdb; from pathlib import Path
RS = Path(__file__).resolve().parents[2]; F = RS / "round19/us_factory/data"; UF = RS / "round20/us_fundamentals/data"
for f in ("forms", "idx", "cat", "tk"): print(f, duckdb.sql(f"describe select * from '{F}/{f}.parquet'").df()[["column_name", "column_type"]].values.tolist(), duckdb.sql(f"select count(*) from '{F}/{f}.parquet'").fetchall())
print(duckdb.sql(f"select * from '{F}/forms.parquet' limit 3").df().to_string()); print(duckdb.sql(f"select form, count(*) n, min(fd) a, max(fd) b from '{F}/cat.parquet' where form like '10-%' group by 1 order by 2 desc limit 8").df().to_string())
z = np.load(F / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); T, N = len(days), len(ciks); yr = days.astype("datetime64[Y]").astype(int) + 1970
v = np.load(UF / "ev.npz"); j, a = v["j"], v["a"].astype(int); w = np.load(UF / "evt2.npz"); print("facts events", len(j), "table", len(w["j"]))
P = np.load(F / "P.npy", mmap_mode="r"); MC = np.load(F / "MC.npy", mmap_mode="r")
n = len(j); px0 = np.full(n, np.nan); lp = np.full(n, np.nan); lag = np.full(n, 99); mc = np.full(n, np.nan); ok = (a >= 260) & (a < T - 2)
o = np.argsort(j, kind="stable"); u, s = np.unique(j[o], return_index=True)
for q, i0 in zip(u, s):
    ix = o[i0:np.searchsorted(j[o], q, side="right")]; ix = ix[ok[ix]]
    if not len(ix): continue
    p = np.array(P[:, q]); m = np.array(MC[:, q]); h = np.flatnonzero(np.isfinite(p))
    if not len(h): continue
    t = a[ix]; k = np.searchsorted(h, t, side="right") - 1; g = k >= 0; ix, t, k = ix[g], t[g], k[g]; px0[ix] = p[t]; lp[ix] = p[h[k]]; lag[ix] = np.minimum(t - h[k], 99); mc[ix] = m[t]
np.savez(Path(__file__).parent / "data/evpx.npz", j=j, a=a, px0=px0, lp=lp, lag=lag, mc=mc)
al = ok & (a <= LAST[j]); dead = END[j] > 0; Y = yr[np.minimum(a, T - 1)]; band = al & (mc >= 5e7) & (mc < 2e9); r = []
key = set(zip(w["j"].tolist(), w["a"].tolist())); inn = np.array([(x, y) in key for x, y in zip(j.tolist(), a.tolist())])
for y in range(2011, 2027):
    m = Y == y; d = lambda c: [int((m & c & ~dead).sum()), int((m & c & dead).sum()), int((m & c & (SRC[j] == 0)).sum())]
    r.append([y, *d(ok), *d(al), *d(al & np.isfinite(mc)), *d(band), *d(band & (lag <= 5) & (lp >= 2)), *d(band & (lag == 0) & (px0 >= 2)), *d(inn & band)])
print(pd.DataFrame(r, columns=["y"] + [f"{s}_{k}" for s in ("facts", "alive", "mc", "band", "p5", "p0", "tab") for k in ("L", "D", "S")]).to_string())

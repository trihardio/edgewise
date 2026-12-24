"""Blind rebuild, step 1: pool, 24 facts of my own, labels, from the round 20 reviewer's panel on the repaired prices and the exchange's foreign flows. Row (i, j) is known at the close of day i."""
import glob, pathlib, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RES = ME.parents[1]; ROOT = RES.parents[1]; D = ME / "data"
MR = RES / "round22/idx_dead/data/mirror/new/scripts/research"
z = np.load(MR / "round20/review_idx_improve/data/panel.npz"); days = pd.DatetimeIndex(z["days"]); nm = z["names"].astype(str)
C, O, H, L, R, val, prev = (z[k] for k in ("C", "O", "H", "L", "R", "val", "prev")); T, N = C.shape
DF = pd.DataFrame; f4 = lambda x: np.asarray(x, "float32")
tr = np.isfinite(C); Cf = f4(DF(C).ffill(limit=60)); v20 = f4(DF(val).rolling(20, min_periods=20).mean())
pool = tr & (v20 >= 1e9) & (R >= 60)
ex = []
for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet"))) + [str(ROOT / "data/cache/brief/idx_official.parquet")]:
    q = pd.read_parquet(f, columns=["date", "code", "fbuy", "fsell", "volume"]); q["date"] = pd.to_datetime(q.date).astype("datetime64[ns]"); q["code"] = q.code.astype(str); q["net"] = f4(q.fbuy - q.fsell); q["volume"] = f4(q.volume); ex.append(q[["date", "code", "net", "volume"]])
ex = pd.concat(ex).drop_duplicates(["date", "code"], keep="last"); a = days.astype("datetime64[ns]").get_indexer(pd.DatetimeIndex(ex.date)); at = {n: k for k, n in enumerate(nm)}; b = ex.code.map(at).fillna(-1).astype(int).to_numpy(); k = (a >= 0) & (b >= 0)
net, vol = (np.full((T, N), np.nan, "float32") for _ in range(2)); net[a[k], b[k]] = ex.net.to_numpy()[k]; vol[a[k], b[k]] = ex.volume.to_numpy()[k]; del ex
# ticks and price limits by date (IDX rules), for fills
def tick(p, new): return np.where(p < 200, 1, np.where(p < 500, 2, np.where(p < 2000, 5, np.where(p < 5000, 10, 25)))).astype("float32")
tk = tick(R, 1) * C / R
Oq = O * R / C; up = prev * (1 + np.where(prev <= 200, .35, np.where(prev <= 5000, .25, .20)))
one = tr & (H == L)
nobuy = ~tr | ~np.isfinite(O) | (Oq >= up - 1.01 * tick(up, 1)) | (one & (R / prev - 1 >= .09)); nosell = ~tr | ~np.isfinite(O) | (one & (R / prev - 1 <= -.065))
r = f4(Cf[1:] / Cf[:-1] - 1); r = np.vstack([np.full((1, N), np.nan, "float32"), r])
roll = lambda x, n, f="mean", m=None: f4(getattr(DF(x).rolling(n, min_periods=m or max(2, n * 3 // 4)), f)())
back = lambda n: f4(np.vstack([np.full((n, N), np.nan, "float32"), Cf[n:] / Cf[:-n] - 1]))
ov = f4(np.vstack([np.full((1, N), np.nan, "float32"), O[1:] / Cf[:-1] - 1])); intra = C / O - 1
i, j = np.nonzero(pool & np.asarray(days.year >= 2007)[:, None]); X = {}
def add(n, x): X[n] = f4(x[i, j])
for n in (1, 5, 10, 20, 60, 120, 250): add(f"m{n}", back(n))
s20, s60, s250 = roll(r, 20, "std"), roll(r, 60, "std"), roll(r, 250, "std", 200)
add("s20", s20); add("s60", s60); add("str", back(250) / s250)
add("hi250", Cf / roll(Cf, 250, "max", 200)); add("lo20", Cf / roll(Cf, 20, "min")); add("ma50", Cf / roll(Cf, 50)); add("ma200", Cf / roll(Cf, 200, "mean", 200))
add("val", np.log(v20)); add("surge", roll(val, 5) / roll(val, 60)); add("clv", roll((C - L) / np.maximum(H - L, 1e-9), 5, "mean", 3)); add("max20", roll(r, 20, "max")); add("ov20", roll(ov, 20)); add("intra20", roll(intra, 20))
for n in (5, 20, 60): add(f"f{n}", roll(np.nan_to_num(net), n) / roll(np.nan_to_num(vol), n) * np.where(np.isfinite(vol), 1, np.nan))
add("range", roll((H - L) / C, 20))
df = DF(X); assert df.shape[1] == 24, df.shape; df = df.groupby(i).rank(pct=True).astype("float32")
df.insert(0, "i", i.astype("int32")); df.insert(1, "j", j.astype("int16"))
# result: buy at the next open, sell at the open 20 sessions later. A name that is shut at the sale is sold at its next open day; one that never trades again within 60 sessions goes at half
def fwd(h, delay=0):
    g = np.full((T, N), np.nan, "float32"); ns = np.full((T + 1, N), T, "int32")
    for t in range(T - 1, -1, -1): ns[t] = np.where(nosell[t], ns[t + 1], t)
    J = np.arange(N); lastC = f4(DF(C).ffill())
    for t in range(T - h - 1 - delay):
        e = t + 1 + delay; s = ns[e + h]; ok = ~nobuy[e]; dead = (s >= T) | (s > e + h + 60); s2 = np.minimum(s, T - 1)
        buy = O[e] + tk[e]; sell = np.where(dead, lastC[min(e + h + 60, T - 1)] * (.5 if e + h + 60 < T else 1), O[s2, J] - tk[s2, J]); g[t] = np.where(ok, sell * .9975 / (buy * 1.0015) - 1, np.nan)
    return g
f20 = fwd(20); np.save(D / "f20.npy", f20); np.save(D / "f20late.npy", fwd(20, 1))
gross = np.full((T, N), np.nan, "float32"); Of = f4(DF(O).bfill(limit=20)); gross[:-21] = Of[21:] / Of[1:-20] - 1
df["y"] = gross[i, j]; df["net"] = f20[i, j]; df.to_parquet(D / "rows.parquet")
m50 = roll(Cf, 50, "mean", 50); ok = tr & np.isfinite(m50); br = ((Cf > m50) & ok).sum(1) / np.maximum(ok.sum(1), 1)
np.savez(D / "base.npz", O=O, C=C, R=R, tk=f4(tk), v20=v20, pool=pool, nobuy=nobuy, nosell=nosell, tr=tr, br=f4(br), days=z["days"], names=nm, X=z["X"], Cl=f4(DF(C).ffill()))
print(df.shape, "days", T, days[0].date(), days[-1].date(), "names", N); u = df.net[df.i >= days.searchsorted(pd.Timestamp("2015-01-01"))]; print("all pool net 20s mean", round(100 * u.mean(), 2), "by year", (100 * df.net.groupby(days.year[df.i]).mean()).round(1).to_dict())

"""Which filing counts say something about the next 21 sessions: mean return of stocks with the feature minus those without, same date and size group, by period."""
from base import *
g = pd.read_parquet(W / "grid.parquet"); z = np.load(W / "fcat.npz"); X, nm = z["X"], z["names"]; r = g.l21.clip(-.95, 1.5).values.copy(); g["q"] = np.digitize(g.mc, [2e9, 1e10]); key = g.t.astype(str) + "_" + g.q.astype(str); r -= pd.Series(r).groupby(key.values).transform("mean").values; a21 = r
r = g.l63.clip(-.95, 2).values.copy(); r -= pd.Series(r).groupby(key.values).transform("mean").values; tt = g.t.values; out = []
for i, n in enumerate(nm):
    x = X[:, i] > 0
    if n.startswith("8-K_252") or x.mean() > .5: x = X[:, i] > np.median(X[:, i])
    if x.sum() < 800: continue
    s = pd.Series(a21[x]).groupby(tt[x]).mean() - pd.Series(a21[~x]).groupby(tt[~x]).mean(); s = s.dropna(); y = yr[s.index.values]; f = lambda v: v.mean() / v.std() * np.sqrt(len(v)); h = [s[(y >= a) & (y <= b)] for a, b in ((2011, 2015), (2016, 2020), (2021, 2026))]
    out.append((n, x.mean() * 100, s.mean() * 1e4, f(s), *[v.mean() * 1e4 for v in h], np.nanmean(r[x]) * 1e4))
o = pd.DataFrame(out, columns=["f", "share%", "bp21", "t", "11-15", "16-20", "21-26", "bp63"]).round(1); print(o.sort_values("t").to_string(index=False))

"""One item at a time: stocks with the 8-K item in the window minus the rest, same date and size group. Then trees and ridge with filing types, 8-K items and price state together."""
from ml2 import *
g = pd.read_parquet(W / "grid.parquet"); z = np.load(W / "fitem.npz"); X, nm = z["X"], z["names"]; key = (g.t.astype(str) + "_" + pd.Series(np.digitize(g.mc, [2e9, 1e10])).astype(str)).values; a = {}
for h in (21, 63): r = g[f"l{h}"].clip(-.95, 1.5 if h == 21 else 2).values.copy(); a[h] = r - pd.Series(r).groupby(key).transform("mean").values
tt = g.t.values; out = []
for i, n in enumerate(nm):
    x = X[:, i] > (0 if (X[:, i] > 0).mean() < .5 else np.median(X[:, i]))
    if x.sum() < 500: continue
    s = (pd.Series(a[21][x]).groupby(tt[x]).mean() - pd.Series(a[21][~x]).groupby(tt[~x]).mean()).dropna(); y = yr[s.index.values]; out.append((n, 100 * x.mean(), 1e4 * s.mean(), s.mean() / s.std() * len(s) ** .5, *[1e4 * s[(y >= p) & (y <= q)].mean() for p, q in ((2011, 2015), (2016, 2020), (2021, 2026))], 1e4 * np.nanmean(a[63][x])))
o = pd.DataFrame(out, columns=["item", "share", "bp21", "t", "11-15", "16-20", "21-26", "bp63"]).round(1).sort_values("t"); print(o.head(26).to_string(index=False)); print(o.tail(8).to_string(index=False), flush=True)
c = np.load(W / "fcat.npz"); FE = feemat(); Xs, ns = state(g, FE); XX = np.column_stack([c["X"], X]); nn = list(c["names"]) + list(nm)
XR = prep(g, np.log1p(XX)); s, C = walk(g, XR, target(g, 21, True), 30000.); np.save(W / "s_ridge_fi.npy", s); report(g, s, target(g, 21, True), "ridge forms+items"); tails(g, s, "ridge f+i", FE); b = C[2026]; k = np.argsort(b); print([(nn[i], round(1e4 * b[i], 1)) for i in k[:14]]); print([(nn[i], round(1e4 * b[i], 1)) for i in k[-10:]], flush=True); del XR
y = target(g, 63, False)
for lab, M, names in (("fi", XX, nn), ("fip", np.column_stack([XX, Xs]), nn + ns)):
    s, u = walk_gbm(g, M, y, 63); np.save(W / f"s_gbm_{lab}.npy", s); tails(g, s, "gbm " + lab, FE); k = u[-1]; print("   most used:", " ".join(f"{names[i]}:{k[i]}" for i in np.argsort(-k)[:14]), flush=True)

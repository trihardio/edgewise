"""Walk-forward boosted trees on filing features, price state, or both. Each January fit on closed trades before the year. Prints tails minus IWM, with the borrow fee."""
from pbook import *
import gbm, sys, time
def state(g, FE): return np.column_stack([np.log(g.mc), np.log(g.p), g.m5, g.m21, g.m126, g.m252, g.sd, np.log((g.dv / g.mc).clip(1e-6, 10)), FE[g.t.values, g.j.values]]).astype("f4"), ["mc", "p", "m5", "m21", "m126", "m252", "sd", "to", "fee"]
def walk_gbm(g, X, y, h, y0=2014, seeds=(1, 2), **kw):
    s = np.full(len(g), np.nan, "f4"); used = []
    for Y in range(y0, 2027):
        c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); tr = np.flatnonzero((g.t.values + h + 1 < c) & np.isfinite(y)); te = np.flatnonzero(g.y.values == Y); b, E = gbm.bins(X[tr]); q = gbm.bins(X[te], E)[0]; s[te] = 0
        for sd in seeds: m = gbm.fit(b, y[tr].astype("f4"), seed=sd, **kw); s[te] += gbm.predict(q, m) / len(seeds)
        used.append(np.bincount(m[2][m[2] >= 0], minlength=X.shape[1]))
    return s, np.array(used)
def tails(g, s, lab, FE, hs=(21, 63)):
    d = g[["t", "j", "y"]].copy(); d["q"] = pd.Series(s).groupby(g.t.values).rank(pct=True).values; d["fee"] = FE[g.t.values, g.j.values]; o = []
    for h in hs: d[f"x{h}"] = g[f"s{h}"].clip(-1, 3) - np.expm1(CI[np.minimum(np.minimum(g.t.values + 1 + h, T), np.maximum(LAST[g.j.values], g.t.values) + 1)] - CI[g.t.values + 1])
    for a, b in ((0, .01), (.01, .03), (.03, .1), (.9, .97), (.97, .99), (.99, 1)):
        q = d[(d.q > a) & (d.q <= b)]; r = []
        for h in hs: v = q.groupby("t")[f"x{h}"].mean(); r.append("%6.2f(t%5.1f)" % (100 * v.mean(), v.mean() / v.std() * np.sqrt(len(v) / max(1, h / 21))))
        w = q.groupby("y").x63.mean() * 100; print(f"{lab:14s} {a:.2f}-{b:.2f} fee {100 * q.fee.mean():4.1f}", " ".join(r), "|", " ".join(f"{str(y)[2:]}:{v:.0f}" for y, v in w.items()), flush=True)
if __name__ == "__main__":
    g = pd.read_parquet(W / "grid.parquet"); z = np.load(W / "fcat.npz"); FE = feemat(); Xs, ns = state(g, FE); Xc, nc = z["X"], list(z["names"]); y = target(g, 63, False); y = y - 0
    for lab, X, nm in (("price", Xs, ns), ("forms", Xc, nc), ("both", np.column_stack([Xc, Xs]), nc + ns)):
        t0 = time.time(); s, u = walk_gbm(g, X, y, 63); np.save(W / f"s_gbm_{lab}.npy", s); tails(g, s, lab, FE); k = u[-1]; print("   ", round(time.time() - t0), "s; most used:", " ".join(f"{nm[i]}:{k[i]}" for i in np.argsort(-k)[:12]))

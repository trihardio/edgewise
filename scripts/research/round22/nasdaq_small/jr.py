"""Jump-only ranking: walk-forward ridge fitted each January on earlier earnings jumps (day 0 over 3%, cap $40-300m), few facts, strong shrinkage; and a plain average of ten facts chosen on data to 2020. -> data/jr.npz"""
from ml1 import *
J = ((e["i2.02"] == 1) & (e.day0 > .03) & (e.mc < 3e8) & (e.p0 >= 2)).values; ix = {n: q for q, n in enumerate(nm)}
def ridge(m, H, lam, y0=2015, cols=None):
    p = np.full(len(e), np.nan, "f4"); cols = np.arange(X.shape[1]) if cols is None else cols
    for yy in range(y0, 2027):
        f = np.searchsorted(yr, yy); t = target(H, m & (ENT + H < f)); tr = np.flatnonzero(m & (ENT + H < f) & np.isfinite(t)); te = np.flatnonzero(m & (e.y.values == yy)); Bn, E = gbm.bins(X[tr][:, cols]); bt = gbm.bins(X[te][:, cols], E)[0]; zf = lambda b_: np.where(b_ > 0, (b_.astype("f4") - 16) / 16, 0).T; A = zf(Bn); G = A.T @ A / len(tr); w = np.linalg.solve(G + lam * np.eye(len(cols)) * np.trace(G) / len(cols), A.T @ (t[tr] - t[tr].mean()) / len(tr)); p[te] = zf(bt) @ w
        if yy == 2026 and lam == 1.: o = np.argsort(-np.abs(w))[:14]; print("weights 2026:", " ".join(f"{nm[cols[q]]} {w[q]:+.3f}" for q in o))
    return p
out = {}
for lam in (.3, 1., 3.): out[f"jr{lam}"] = rel(np.mean([ridge(J, H, lam) for H in (21, 42)], 0), J)
ten = {"vs": 1, "f_at": 1, "sd60": -1, "m126": 1, "f_cfoa": 1, "hi52": 1, "f_fcfa": 1, "f_qdcfo": 1, "gap": 1, "h_f424B5": -1}; s = np.zeros(len(e)); i = np.flatnonzero(J); o = np.argsort(e.k.values[i], kind="stable"); i = i[o]
for n, w in ten.items(): v = pd.Series(X[i, ix[n]]); s[i] += w * (v.rolling(600, min_periods=100).rank(pct=True).fillna(.5).values - .5)
s[~J] = np.nan; out["ten"] = rel(s, J); np.savez(W / "jr.npz", **({**dict(np.load(W / "jr.npz")), **out} if (W / "jr.npz").exists() else out)); a = np.load(W / "ml_a.npz")["all_mix"]; out["ml_all"] = rel(a, J); out["mean ten+ml"] = rel(np.nanmean([out["ten"], out["ml_all"]], 0), J); hs = spread(e.j.values, np.minimum(ENT, T - 1), e.mc.values)
for n, r in out.items():
    for b, lo, hi in (("40-150m", 4e7, 1.5e8), ("150-300m", 1.5e8, 3e8)):
        for c, d in ((.8, 1.1), (.5, .8), (0, .5)): u = (r >= c) & (r < d) & (hs < .015) & (e.day0.values > .05) & (e.mc.values >= lo) & (e.mc.values < hi) & (e.y.values >= 2016); f = [cm(e[f"x{h}"].values[u], e.k.values[u]) for h in (21, 42)]; g = [100 * np.nanmean(np.clip(e.x42.values[u & w], -1, 3)) for w in (e.y.values <= 2020, e.y.values > 2020)]; print(f"{n:12s} {b:8s} {c}-{d} n{u.sum():5d}", " ".join("%.1f(%.1f)" % (100 * q[0], q[1]) for q in f), "| x42 to20 %.1f, 21on %.1f" % tuple(g))

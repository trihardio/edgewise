"""Walk-forward ranking of 8-K sessions of small companies: each January fit on events whose window has closed. ml1.py <tag> [feature file] -> data/ml_<tag>.npz (scores: ridge, trees) and a table of the top cuts"""
from book22 import *
import gbm
e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / (sys.argv[2] if len(sys.argv) > 2 else "k8_x.npz")); X, nm = z["X"], z["names"]; tag = sys.argv[1]; ENT = e.ent.values
def target(H, m):
    """m: only events whose window has closed before the fit, so the quarter's mean and spread hold nothing from later"""
    y = np.clip(e[f"x{H}"].values.astype("f8"), -.9, 2); q = pd.Series(np.where(m, y, np.nan)).groupby(e.k.values // 63); return np.clip((y - q.transform("mean").values) / q.transform("std").values, -3, 4)
def rel(p, m):
    """share of the scores of the previous 250 sessions below this one, same family of events"""
    o = np.full(len(p), np.nan); i = np.flatnonzero(m & np.isfinite(p)); i = i[np.argsort(e.k.values[i], kind="stable")]; k = e.k.values[i]; v = p[i]; a = np.searchsorted(k, k - 250); b = np.searchsorted(k, k)
    for n in range(len(i)):
        if b[n] - a[n] > 200: o[i[n]] = (v[a[n]:b[n]] < v[n]).mean()
    return o
def walk(m, H, kind, y0=2015, seeds=2, cols=None):
    p = np.full(len(e), np.nan, "f4"); cols = np.arange(X.shape[1]) if cols is None else cols
    for yy in range(y0, 2027):
        f = np.searchsorted(yr, yy); t = target(H, m & (ENT + H < f)); tr = np.flatnonzero(m & (ENT + H < f) & np.isfinite(t)); te = np.flatnonzero(m & (e.y.values == yy)); Bn, E = gbm.bins(X[tr][:, cols]); bt = gbm.bins(X[te][:, cols], E)[0]
        if kind == "gbm": p[te] = np.mean([gbm.predict(bt, gbm.fit(Bn, t[tr].astype("f4"), seed=s, minleaf=300, ntree=200)) for s in range(1, seeds + 1)], 0)
        else: zf = lambda b_: np.where(b_ > 0, (b_.astype("f4") - 16) / 16, 0).T; A = zf(Bn); G = A.T @ A / len(tr); w = np.linalg.solve(G + .1 * np.eye(len(cols)) * np.trace(G) / len(cols), A.T @ t[tr] / len(tr)); p[te] = zf(bt) @ w
    return p
def show(nm_, r, m, hs):
    ok = m & (e.p0.values >= 2) & (hs < .015)
    for b, lo, hi in (("40-300m", 4e7, 3e8), ("300m-1bn", 3e8, 1e9)):
        for c, d in ((.98, 1.1), (.95, .98), (.9, .95), (0, .05)):
            u = ok & (r >= c) & (r < d) & (e.mc.values >= lo) & (e.mc.values < hi); q = [cm(e[f"x{h}"].values[u], e.k.values[u]) for h in (21, 42, 63)]; yy = pd.Series(np.clip(e.x42.values[u], -1, 3)).groupby(e.y.values[u]).mean(); print(f"{nm_[:18]:18s} {b:8s} {c:.2f}-{min(d,1):.2f} n{int(u.sum()):5d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * a[0], a[1]) for h, a in zip((21, 42, 63), q)), "| x42", " ".join(f"{100*v:.0f}" for v in yy), flush=True)
if __name__ == "__main__":
    hs = spread(e.j.values, np.minimum(ENT, T - 1), e.mc.values); er = e["i2.02"].values == 1; out = {}
    for fam, m in (("all", np.ones(len(e), bool)),):
        S = []
        for H in (21, 42):
            for kd in ("ridge", "gbm"): p = walk(m, H, kd); r = rel(p, m); out[f"{fam}_{kd}_{H}"] = r.astype("f4"); S.append(r)
        r = rel(np.mean(S, 0), m); out[f"{fam}_mix"] = r.astype("f4"); show(f"{fam} mix", r, m, hs); np.savez(W / f"ml_{tag}.npz", hs=hs, **out)

"""Walk-forward ridge on filing features. Each January: fit on 21-session returns that closed before the year, score the year. Rank features per date. -> scores, IC, decile spreads."""
from base import *
from feefit import charge, first_print
import pickle
def load(extra=()):
    g = pd.read_parquet(W / "grid.parquet"); z = np.load(W / "fcat.npz"); X = [np.log1p(z["X"])]; nm = list(z["names"])
    for f in extra: q = np.load(W / f"{f}.npz"); X.append(q["X"]); nm += list(q["names"])
    return g, np.column_stack(X).astype("f4"), nm
def prep(g, X):
    """demean and scale per date"""
    X = X.copy(); t = g.t.values; b = np.flatnonzero(np.r_[True, t[1:] != t[:-1], True])
    for a, z in zip(b[:-1], b[1:]): x = X[a:z]; x = np.nan_to_num(x - np.nanmean(x, 0)); s = x.std(0); X[a:z] = np.where(s > 1e-6, x / np.maximum(s, 1e-6), 0).clip(-6, 6)
    return X
def target(g, h=21, neutral=True):
    y = g[f"l{h}"].clip(-.95, 1.5).values.astype(float); t = g.t.values; b = np.flatnonzero(np.r_[True, t[1:] != t[:-1], True]); o = np.full(len(y), np.nan)
    F_ = np.column_stack([np.ones(len(g)), np.log(g.mc), g.sd.rank(pct=True), np.log(g.sd.clip(.003)), g.m126.fillna(0).clip(-2, 2), g.m21.fillna(0).clip(-1, 1), g.m252.fillna(0).clip(-2, 2)])
    for a, z in zip(b[:-1], b[1:]):
        v = y[a:z]; ok = np.isfinite(v)
        if ok.sum() < 200: continue
        if neutral: c = np.linalg.lstsq(F_[a:z][ok], v[ok], rcond=None)[0]; r = v - F_[a:z] @ c
        else: r = v - v[ok].mean()
        o[a:z] = np.clip(r, -.6, .6)
    return o
def walk(g, X, y, lam=3000., y0=2014, h=21, win=99):
    s = np.full(len(g), np.nan, "f4"); C = {}
    for Y in range(y0, 2027):
        c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); tr = (g.t.values + h + 1 < c) & np.isfinite(y) & (g.t.values >= c - win * 252); te = g.y.values == Y
        A = X[tr]; b = np.linalg.solve(A.T @ A + lam * np.eye(X.shape[1]), A.T @ y[tr].astype("f4")); s[te] = X[te] @ b; C[Y] = b
    return s, C
def report(g, s, y, lab=""):
    d = pd.DataFrame(dict(t=g.t, y=g.y, s=s, r=y)).dropna(); ic = d.groupby("t").apply(lambda q: q.s.corr(q.r, method="spearman"), include_groups=False); yy = yr[ic.index.values]; d["q"] = d.groupby("t").s.rank(pct=True); hi = d[d.q > .9].groupby("t").r.mean(); lo = d[d.q <= .1].groupby("t").r.mean(); sp = hi - lo
    print(f"{lab:16s} IC {ic.mean():.4f} t {ic.mean() / ic.std() * np.sqrt(len(ic)):.1f} | top {1e4 * hi.mean():.0f}bp (t {hi.mean() / hi.std() * len(hi) ** .5:.1f}) bottom {1e4 * lo.mean():.0f}bp (t {lo.mean() / lo.std() * len(lo) ** .5:.1f}) | spread by year", " ".join(f"{str(a)[2:]}:{1e4 * v:.0f}" for a, v in sp.groupby(yr[sp.index.values]).mean().items()), flush=True)
if __name__ == "__main__":
    import sys
    ex = sys.argv[1:]; g, X, nm = load(ex); X = prep(g, X)
    for neu in (True, False):
        y = target(g, 21, neu)
        for lam in (300., 3000., 30000.): s, C = walk(g, X, y, lam); report(g, s, y, f"neu{int(neu)} lam{lam:.0f}")
    b = C[2026]; o = np.argsort(b); print("most negative", [(nm[i], round(1e4 * b[i], 1)) for i in o[:14]]); print("most positive", [(nm[i], round(1e4 * b[i], 1)) for i in o[-14:]])

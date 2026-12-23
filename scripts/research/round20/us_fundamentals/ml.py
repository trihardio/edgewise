"""Walk-forward ranking: for each test year a model is fitted on earlier months whose return window had closed. -> data/pred_<set>.npz (rows x models)
usage: ml.py <feature set: all|acct|price> <H months> [ridge|gbm ...]"""
from lib import *
import gbm, time
def load(): r = np.load(D / "rows.npz"); return {k: r[k] for k in r.files}
def cols(names, s):
    pre = {"all": ("m_", "v_", "f_"), "acct": ("v_", "f_", "m_iss"), "price": ("m_r", "m_hi", "m_sd", "m_mc", "m_age", "m_hs", "m_turn"), "q": ("f_", "m_iss")}[s]; return np.flatnonzero([n.startswith(pre) for n in names])
def target(y, mi, kind):
    """within-month: 'rank' in [-1,1], or 'ret' clipped and put over the month's spread"""
    o = np.full(len(y), np.nan, "f4")
    for m in np.unique(mi):
        k = np.flatnonzero((mi == m) & np.isfinite(y))
        if len(k) < 100: continue
        v = y[k]
        if kind == "rank": o[k] = 2 * (np.argsort(np.argsort(v)) + .5) / len(k) - 1
        else: v = np.clip(v, -.9, np.quantile(v, .99)); o[k] = np.clip((v - v.mean()) / v.std(), -3, 4)
    return o
def walk(X, t, mi, ytt, H, fit_pred, y0=2014, y1=2026):
    """ytt: calendar year of each month index. Signals of Dec y-1 .. Nov y belong to test year y"""
    out = np.full(len(mi), np.nan, "f4"); ty = np.array([yr[ME_IX[m]] + (mo[ME_IX[m]] % 12 == 11) for m in range(len(ME_IX))])
    for y in range(y0, y1 + 2):
        te = np.flatnonzero(ty[mi] == y)
        if not len(te): continue
        f = mi[te].min(); tr = np.flatnonzero((mi + H <= f - 1) & np.isfinite(t)); out[te] = fit_pred(tr, te)
    return out
def ridge(X, t, lam=.1):
    def g(tr, te): A = X[tr].astype("f4"); G = A.T @ A / len(tr); w = np.linalg.solve(G + lam * np.eye(G.shape[0]) * np.trace(G) / G.shape[0], A.T @ t[tr] / len(tr)); return X[te].astype("f4") @ w
    return g
def tree(X, t, seeds=3, **k):
    def g(tr, te):
        s = tr if len(tr) < 250000 else np.random.default_rng(1).choice(tr, 250000, replace=False); b, E = gbm.bins(X[s].astype("f4")); bt = gbm.bins(X[te].astype("f4"), E)[0]; return np.mean([gbm.predict(bt, gbm.fit(b, t[s], seed=z, **k)) for z in range(1, seeds + 1)], 0)
    return g
def report(nm, p, y, mi, H, q=10):
    """mean H-month return over the month's mean by tenth, yearly rate, by test year; IC t from non-overlapping months"""
    ms = [m for m in np.unique(mi) if np.isfinite(p[mi == m]).sum() > 200 and np.isfinite(y[mi == m]).any()]; T_ = []; ic = []
    for m in ms:
        k = np.flatnonzero((mi == m) & np.isfinite(p) & np.isfinite(y)); r = np.argsort(np.argsort(p[k])) * q // len(k); v = np.clip(y[k], -1, 5); T_.append([v[r == i].mean() - v.mean() for i in range(q)]); ic.append(np.corrcoef(np.argsort(np.argsort(p[k])), np.argsort(np.argsort(v)))[0, 1])
    T_, ic = np.array(T_), np.array(ic); yy = yr[ME_IX[ms]]; s = T_.mean(0) * 1200 / H; print(f"{nm:16s} IC {ic.mean():.3f} t {ic[::H].mean() / ic[::H].std() * np.sqrt(len(ic[::H])):4.1f} | " + " ".join(f"{a:5.1f}" for a in s) + " | top by yr " + " ".join(f"{T_[yy == a, -1].mean() * 1200 / H:.0f}" for a in np.unique(yy)) + " | bot " + " ".join(f"{T_[yy == a, 0].mean() * 1200 / H:.0f}" for a in np.unique(yy)), flush=True)
if __name__ == "__main__":
    s, H = sys.argv[1], int(sys.argv[2]); kinds = sys.argv[3:] or ["ridge", "gbm"]; d = load(); X, mi, y = d["X"], d["mi"].astype(int), d[f"y{H}"]; X = X[:, cols(d["names"], s)]; o = {}; t0 = time.time()
    for tk in ("rank", "ret"):
        t = target(y, mi, tk)
        for k in kinds:
            p = walk(X, t, mi, None, H, ridge(X, t) if k == "ridge" else tree(X, t)); o[f"{k}_{tk}"] = p; report(f"{s}{H} {k}_{tk}", p, y, mi, H); print(round(time.time() - t0), "s", flush=True)
    np.savez(D / f"pred_{s}{H}{'' if len(kinds) > 1 else kinds[0]}.npz", **o)

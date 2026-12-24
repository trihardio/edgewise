"""Own walk-forward scores. Each January: fit on filings ($50m+, $1+) whose window closed before the year began. -> data/scores.npz"""
import numpy as np, ctypes, sys, warnings; warnings.simplefilter("ignore")
G = ctypes.CDLL("../../round20/review_us_fundamentals/data/mygbm.so"); fp = lambda x: x.ctypes.data_as(ctypes.c_void_p)
def gbm(X, y, Z, seed, trees=250, depth=4, lr=.05, rs=.5, fs=.3, ml=100, l2=20.):
    X = np.asfortranarray(X); Z = np.asfortranarray(Z); o = np.zeros(len(Z), "f4"); im = np.zeros(X.shape[1], "f4")
    G.fit(fp(X), fp(y.astype("f4")), *X.shape, fp(Z), len(Z), fp(o), fp(im), trees, depth, ctypes.c_double(lr), ctypes.c_double(rs), ctypes.c_double(fs), ml, ctypes.c_double(l2), ctypes.c_uint64(seed)); return o, im
def bins(X, tr, n):   # quantile edges from the training rows only; missing = 0
    B = np.zeros(X.shape, "u1")
    for f in range(X.shape[1]):
        v = X[tr, f]; v = v[np.isfinite(v)]
        if len(v) < 500: continue
        e = np.unique(np.quantile(v, np.arange(1, n) / n)); B[:, f] = np.where(np.isfinite(X[:, f]), 1 + np.searchsorted(e, X[:, f], side="right"), 0)
    return B
def ridge(B, y, Z, lam=.05):   # bins as centred ranks, missing at the middle with its own flag
    mx = np.maximum(B.max(0), 1).astype("f4"); f = lambda q: np.hstack([np.where(q > 0, (q - .5) / mx - .5, 0), (q == 0)]).astype("f4")
    A = f(B); mu = A.mean(0); A -= mu; C = A.T @ A / len(A); w = np.linalg.solve(C + lam * np.eye(len(C)) * np.mean(np.diag(C)), A.T @ (y - y.mean()) / len(A)); return (f(Z) - mu) @ w
if __name__ == "__main__":
    a, p = np.load("../../round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True), np.load("data/ev.npz"); ix, t0, e0, mc, lp, days = (p[k] for k in ("ix", "t0", "e0", "mc", "lp", "days"))
    u = np.flatnonzero((mc >= 5e7) & (lp >= 1) & (days[t0] >= np.datetime64("2010-06-01"))); XA = a["X"][ix[u]]; m = mc[u]; r = lambda k: a["r_" + k][ix[u]] / m
    V = np.array([r("ni"), r("s"), r("gp"), r("cf"), r("cf") - r("cx"), r("eq"), r("cash"), r("cash") - r("debt"), r("ca") - r("tl"), r("rd"), r("dni"), r("ds"), r("dgp"), r("dcf"), r("ta"), r("iss"), r("rep"), r("oi"), r("niq")], "f4").T
    vn = ["v_" + k for k in "ni s gp cf fcf eq cash ncash ncav rd dni ds dgp dcf ta iss rep oi niq".split()]
    ALL = np.hstack([XA, V, p["X"][u]]); names = list(a["names"]) + vn + list(p["names"]); na = XA.shape[1]; del V, XA; print(ALL.shape, flush=True)
    yr = days[t0[u]].astype("datetime64[Y]").astype(int) + 1970; qt = days[t0[u]].astype("datetime64[M]").astype(int) // 3; S = {}
    for H in (10, 21, 42):
        x = p[f"x{H}"][u]; y = np.full(len(u), np.nan)
        for q in np.unique(qt):   # winsorised and standardised inside the quarter
            i = np.flatnonzero((qt == q) & np.isfinite(x)); 
            if len(i) > 50: v = np.clip(x[i], *np.quantile(x[i], [.01, .99])); y[i] = (v - v.mean()) / v.std()
        for s, F in (("all", slice(None)), ("acc", slice(0, na))):
            T, L = np.full(len(u), np.nan, "f4"), np.full(len(u), np.nan, "f4"); imp = 0
            for Y in range(2013, 2027):
                j1 = np.searchsorted(days, np.datetime64(f"{Y}-01-01")); tr = np.flatnonzero(np.isfinite(y) & (e0[u] + H < j1) & (e0[u] >= 0)); te = np.flatnonzero(yr == Y); w = np.r_[tr, te]; A = ALL[w][:, F]; n = len(tr); B = bins(A, np.arange(n), 64)
                for sd in (1, 2): o, im = gbm(B[:n], y[tr], B[n:], sd * 100 + Y); T[te] = np.nan_to_num(T[te]) + o; imp = imp + im
                B = bins(A, np.arange(n), 32); L[te] = ridge(B[:n], y[tr], B[n:])
            S[f"{s}_t{H}"], S[f"{s}_r{H}"] = T, L; k = np.isfinite(T) & np.isfinite(y); print(H, s, "rank corr with result: trees", round(float(np.corrcoef(T[k].argsort().argsort(), y[k].argsort().argsort())[0, 1]), 4), "ridge", round(float(np.corrcoef(L[k].argsort().argsort(), y[k].argsort().argsort())[0, 1]), 4), "top facts", [str(np.array(names)[F][f]) for f in np.argsort(-imp)[:10]], flush=True)
    np.savez("data/scores.npz", u=u, **S)

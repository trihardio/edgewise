"""ctypes wrapper of gbm.c. bins(X) turns a float matrix into 32 rank bins per column (missing = bin 0)."""
import ctypes, subprocess
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; so = H / "data/gbm.so"
if not so.exists() or so.stat().st_mtime < (H / "gbm.c").stat().st_mtime: subprocess.run(["cc", "-O3", "-mcpu=native", "-shared", "-fPIC", "-o", str(so), str(H / "gbm.c")], check=True)
L = ctypes.CDLL(str(so)); A = lambda t: np.ctypeslib.ndpointer(t, flags="C"); I, D_ = ctypes.c_int, ctypes.c_double
L.fit.argtypes = [A(np.uint8), A(np.float32), I, I, I, I, D_, D_, I, D_, D_, ctypes.c_ulonglong, A(np.int32), A(np.int32), A(np.float32)]; L.predict.argtypes = [A(np.uint8), I, I, I, A(np.int32), A(np.int32), A(np.float32), A(np.float32)]; L.fit.restype = L.predict.restype = None
def edges(x):
    x = x[np.isfinite(x)]
    if not len(x): return np.array([0.])
    u = np.unique(x[:: max(1, len(x) // 200000)]); return u[:-1] + np.diff(u) / 2 if len(u) <= 30 else np.unique(np.quantile(x, np.linspace(0, 1, 32)[1:-1]))
def bins(X, E=None):
    """(p, n) uint8, one row per feature, and the edges; pass edges from the training years to later years"""
    E = E or [edges(X[:, f]) for f in range(X.shape[1])]; o = np.zeros((X.shape[1], X.shape[0]), np.uint8)
    for f, e in enumerate(E): v = X[:, f]; o[f] = np.where(np.isfinite(v), 1 + np.searchsorted(e, v)[:].clip(0, 30), 0)
    return o, E
def fit(B, y, ntree=150, depth=4, lr=.05, lam=200., minleaf=400, col=.4, row=.5, seed=1):
    p, n = B.shape; F, T_, V = np.zeros(ntree * (2 ** depth - 1), np.int32), np.zeros(ntree * (2 ** depth - 1), np.int32), np.zeros(ntree * 2 ** depth, np.float32); L.fit(np.ascontiguousarray(B), np.ascontiguousarray(y, np.float32), n, p, ntree, depth, lr, lam, minleaf, col, row, seed, F, T_, V); return ntree, depth, F, T_, V
def predict(B, m): o = np.zeros(B.shape[1], np.float32); L.predict(np.ascontiguousarray(B), B.shape[1], m[0], m[1], m[2], m[3], m[4], o); return o
if __name__ == "__main__":   # finds an interaction a line cannot
    r = np.random.default_rng(0); X = r.normal(size=(40000, 12)); f = lambda X: .1 * (X[:, 0] > 0) * (X[:, 3] < -.5); y = f(X) + r.normal(size=40000) * .3; b, E = bins(X[:30000]); m = fit(b, (y - y[:30000].mean())[:30000]); q = predict(bins(X[30000:], E)[0], m); c = np.corrcoef(q, f(X[30000:]))[0, 1]; print("corr with truth", c.round(2)); assert c > .8

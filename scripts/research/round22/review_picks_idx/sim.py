"""Own account: K slots of 1/K, orders fixed at the close, filled at the next open one tick worse, whole lots, price-limit locks, half written off after 60 sessions without a trade."""
import ctypes, pathlib, subprocess, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"
class Acc:
    def __init__(s):
        b = np.load(D / "base.npz"); s.days = pd.DatetimeIndex(b["days"]); s.O, s.C, s.Cl, s.R, s.tk, s.v20, s.nb, s.ns, s.tr, s.br, s.pool = (b[k] for k in ("O", "C", "Cl", "R", "tk", "v20", "nobuy", "nosell", "tr", "br", "pool")); s.adj = s.C / s.R
        s.yr = np.asarray(s.days.year); s.T, s.N = s.O.shape; t = np.where(s.tr, np.arange(s.T)[:, None], -1); s.lt = np.maximum.accumulate(t, 0)
    def order(s, score, top=60):
        x = np.where(s.pool & np.isfinite(score), score, -np.inf); o = np.argsort(-x, 1, kind="stable")[:, :top]; return np.where(np.isfinite(np.take_along_axis(x, o, 1)), o, -1)
    def run(s, od, hold, gate=0., K=20, cap=1e8, a=None, cx=1., lag=0, perday=99, log=None):
        a = a or s.days.searchsorted(pd.Timestamp("2012-01-02")); cash, eq = cap, cap; h = {}; out = np.zeros(s.T); expo = np.zeros(s.T)   # h: name -> [shares in adjusted units, session bought, cost]
        for t in range(a, s.T):
            q = t - 1 - lag                                                             # decided at the close of q
            for n in [n for n, p in h.items() if t - p[1] >= hold]:
                if not s.ns[t, n]: px = s.O[t, n] - cx * s.tk[t, n]; v = h[n][0] * px * (1 - .0025 * cx); cash += v; log is not None and log.append((h[n][1], t, n, v / h[n][2] - 1)); del h[n]
                elif t - s.lt[t, n] >= 60: v = h[n][0] * s.Cl[t, n] * .5; cash += v; log is not None and log.append((h[n][1], t, n, v / h[n][2] - 1)); del h[n]
            want = 0 if s.br[q] <= gate else min(K - len(h), perday); size = min(eq / K, cap * 1e9) 
            if want > 0:
                for n in [n for n in od[q] if n >= 0 and n not in h][:want]:
                    if s.nb[t, n]: continue
                    adj = s.C[q, n] / s.R[q, n]; px = s.O[t, n] + cx * s.tk[t, n]; money = min(size, .05 * s.v20[q, n], cash / (1 + .0015 * cx))
                    lots = np.floor(money / (px / adj * 100)); 
                    if lots < 1: continue
                    sh = lots * 100 / adj; c = sh * px * (1 + .0015 * cx); cash -= c; h[n] = [sh, t, c]
            v = cash + sum(p[0] * s.Cl[t, n] for n, p in h.items()); out[t] = v / eq - 1; expo[t] = 1 - cash / v; eq = v
        return out, expo
def fast(s, od, hold, gate=0., K=20, cap=1e8, a=None, cx=1., lag=0, log=False):
    """The C version of Acc.run; returns daily returns, exposure and, on request, the trades (in, out, column, result, weight, gain as a share of equity)."""
    so, c = D / "acc.so", ME / "acc.c"
    if not so.exists() or so.stat().st_mtime < c.stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(c), "-lm"], check=True)
    L = ctypes.CDLL(str(so)).run; P = lambda x: x.ctypes.data_as(ctypes.c_void_p); d = ctypes.c_double; g = lambda x, t: np.ascontiguousarray(x, t)
    if not hasattr(s, "_c"): s._c = [g(x, "float32") for x in (s.O, s.Cl, s.C, s.R, s.tk, s.v20)] + [g(s.nb, "uint8"), g(s.ns, "uint8"), g(s.lt, "int32"), g(np.nan_to_num(s.br), "float32")]
    a = a or s.days.searchsorted(pd.Timestamp("2012-01-02")); od = g(od, "int32"); out, ex = np.zeros(s.T), np.zeros(s.T); lg = np.zeros((20000, 6)) if log else None
    n = L(s.T, s.N, int(a), P(od), od.shape[1], int(hold), d(gate), K, d(cap), d(cx), int(lag), *map(P, s._c), P(out), P(ex), P(lg) if log else None, 20000)
    return (out, ex, lg[:n]) if log else (out, ex)
def stat(r, days, a="2016-01-01"):
    q = np.asarray(days >= pd.Timestamp(a)); r = r[q]; d = days[q]; e = np.cumprod(1 + r); n = (d[-1] - d[0]).days / 365.25
    return dict(cagr=round(100 * (e[-1] ** (1 / n) - 1), 1), sh=round(r.mean() / r.std() * np.sqrt(len(r) / n), 2), dd=round(100 * (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(), 1), yr={int(y): round(100 * (np.prod(1 + r[d.year == y]) - 1)) for y in np.unique(d.year)})

import ctypes as C, pathlib, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; L = C.CDLL(str(ME / "data/acct.so")); p_ = lambda x: x.ctypes.data_as(C.c_void_p); A = np.ascontiguousarray
z = np.load(ME / "data/px.npz"); X = {k: z[k] for k in z.files}; days = pd.DatetimeIndex(X["days"]); yr = days.year.to_numpy(); T, N = X["C"].shape; i0 = yr >= 2011; b0 = int(np.argmax(i0)); rf = X["rate"].astype(float)
BANDS = (.01, .015, .02, .025, .03, .035, .04, .05)
def acct(W, B, mode, cx=1., P=None, cap=1e8, cmax=.10, lag=0, rate=rf, start=None, ent=-1., skip=0., seed=1, pre=0):
    o = {k: np.zeros(T) for k in ("ret", "turn", "cost", "inv")}; o["pnl"] = np.zeros(N); P = X["O"] if P is None else P
    L.run(N, start or b0, T, *[p_(A(v, "float32")) for v in (P, X["F"], X["adj"], X["tk"], X["v20"])], *[p_(A(X[k], "uint8")) for k in ("nobuy", "nosell", "tr")], p_(A(W, "float32")), lag, p_(A(rate, "float64")), p_(A(np.broadcast_to(B, T), "float64")), mode,
          C.c_double(cap), C.c_double(cx), C.c_double(cmax), C.c_double(ent), C.c_double(skip), C.c_uint(seed), pre, *[p_(o[k]) for k in ("ret", "turn", "cost", "inv", "pnl")]); return o
def xs(r, i=i0): e = (r - rf)[i]; return e.mean() / e.std() * 243 ** .5
def stat(r, i=i0):
    x = r[i]; eq = np.cumprod(1 + x); y = len(x) / 243; dd = 1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]; Y = {int(k): round(100 * (np.prod(1 + r[(yr == k)]) - 1)) for k in np.unique(yr[i])}
    ex = lambda n: 100 * (np.prod([1 + v / 100 for v in sorted(Y.values())[:-n]]) ** (1 / (y - n)) - 1)
    return dict(cagr=round(100 * (eq[-1] ** (1 / y) - 1), 1), sharpe=round(x.mean() / x.std() * 243 ** .5, 2), dd=round(100 * dd.max(), 1), ex1=round(ex(1), 1), ex2=round(ex(2), 1), years=Y)
def diff(n, o, i=i0):
    """New minus old at the old one's swings: points a year, t by day and by month, years better, Sharpe difference."""
    a, b = (n - rf)[i], (o - rf)[i]; a = a * b.std() / a.std(); d = a - b; m = pd.Series(d, days[i]).groupby(days[i].to_period("M")).sum(); y = pd.Series(d, yr[i]).groupby(level=0).sum()
    return f"+{100 * d.mean() * 243:.1f} pt/yr t {d.mean() / d.std() * len(d) ** .5:.1f} (months t {m.mean() / m.std() * len(m) ** .5:.1f}) {int((y > 0).sum())}/{len(y)} yrs dSh {xs(n, i) - xs(o, i):+.2f} plain {100 * (n[i].mean() - o[i].mean()) * 243:+.1f}"
def pick(W, modes, bands=BANDS, **k):
    """January choice by Sharpe over bills on all earlier years since 2011 (1%, first mode, in 2011-12)."""
    V = [(m, b) for m in modes for b in bands]; R = [acct(W, b, m, **k)["ret"] for m, b in V]; ch = {}
    for Y in range(2013, 2027): i = (yr >= 2011) & (yr < Y); ch[Y] = V[int(np.argmax([xs(r, i) for r in R]))]
    return dict(zip(V, R)), ch

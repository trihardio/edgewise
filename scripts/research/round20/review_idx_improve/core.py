"""Own indicators, voters and account for the 'IDX Vote Book', written from the claim's text. Row t of every signal array is known at the close of t."""
import ctypes as C, itertools, pathlib, subprocess
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; R19 = ME.parents[1] / "round19"; CAP = 1e8


def tick(p):
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1., 2., 5., 10.], 25.)


def bands(R, prev, days):
    """Highest and lowest quoted price the exchange allows that day (watch-list and FCA names have tighter ones, handled as one-price days)."""
    d = days.values[:, None]; D = lambda s: np.datetime64(s); base = np.where(prev < 50, .35, np.where(prev <= 200, .35, np.where(prev <= 5000, .25, .20)))
    lo = np.where(d < D("2015-08-25"), base, np.where(d < D("2017-01-03"), .10, np.where(d < D("2020-03-10"), base, np.where(d < D("2023-06-05"), .07, np.where(d < D("2023-09-04"), .15, np.where(d < D("2025-04-08"), base, .15))))))
    return prev * (1 + base), prev * (1 - lo)


def load(price="O"):
    z = np.load(ME / "data/panel.npz"); p = {k: z[k] for k in ("O", "H", "L", "C", "R", "val", "prev", "vw", "src", "X")}; days = pd.DatetimeIndex(z["days"]); nm = z["names"]
    C = p["C"]; T, N = C.shape; F = pd.DataFrame; Cf = F(C).ffill(limit=60); tr = np.isfinite(C); f4 = lambda x: np.asarray(x, "float32")
    v20 = F(p["val"]).rolling(20, min_periods=20).mean().to_numpy(); act = F(tr.astype("float32")).rolling(20, min_periods=20).mean().to_numpy(); age = np.cumsum(tr, 0)
    pool = tr & (act >= .9 - 1e-6) & (age >= 60) & (p["R"] >= 60) & (v20 >= 1e9)
    s50, s100, s200 = (f4(Cf.rolling(n, min_periods=n).mean()) for n in (50, 100, 200)); cf = Cf.to_numpy()
    m = np.isfinite(s50) & tr; br = np.where(m.sum(1) > 0, ((C > s50) & m).sum(1) / np.maximum(m.sum(1), 1), np.nan)
    hi250 = f4(Cf.rolling(250, min_periods=200).max()); hi22 = f4(Cf.rolling(22, min_periods=20).max())
    ret = Cf / Cf.shift(1) - 1; sm = ((Cf / Cf.shift(252) - 1) / ret.rolling(250, min_periods=200).std()).to_numpy(); sm = np.where(pool & np.isfinite(sm), sm, np.nan); smp = f4(F(sm).rank(axis=1, pct=True))
    pc = Cf.shift(1).to_numpy(); TR = np.fmax(p["H"] - p["L"], np.fmax(abs(p["H"] - pc), abs(p["L"] - pc)))
    a14, a22 = (f4(F(TR).ewm(alpha=1 / n, min_periods=n, ignore_na=True).mean().ffill()) for n in (14, 22))
    X = pd.Series(p["X"]); x50, x200 = X.rolling(50).mean(), X.rolling(200).mean()
    gate = np.stack([np.ones(T, bool), br > .3, br > .4, br > .5, (X > x50).to_numpy(), ((X > x200) & (x50 > x200)).to_numpy()])
    r5 = (Cf / Cf.shift(5) - 1).to_numpy(); lead = pool & (s50 > s200) & (C > s50) & (C >= .95 * hi250) & np.isfinite(smp)
    adj = C / p["R"]; tk = tick(p["R"]).astype("float32") * adj                         # one tick in adjusted price
    Oq = p[price] / adj; up, dn = bands(p["R"], p["prev"], days); pr = p["prev"]; one = tr & (p["H"] == p["L"])
    nobuy = ~tr | ~np.isfinite(Oq) | (Oq >= up - 1.01 * tick(up)) | (one & (p["R"] / pr - 1 >= .09))
    nosell = ~tr | ~np.isfinite(Oq) | (one & ((p["R"] <= dn + 1.01 * tick(dn)) | (p["R"] / pr - 1 <= -.065)))
    ma100 = s100
    return dict(O=f4(p[price]), H=p["H"], L=p["L"], C=C, Cf=f4(cf), R=p["R"], adj=f4(adj), tk=f4(tk), v20=f4(v20), pool=pool, br=br, smp=smp, a14=a14, a22=a22, hi22=hi22, ma100=ma100, gate=gate, r5=f4(r5), lead=lead,
                nobuy=nobuy, nosell=nosell, tr=tr, days=days, names=nm, X=p["X"], src=p["src"])


def order(score, ok, top):
    """For each day the columns of the best `top` scores among ok, -1 padded."""
    s = np.where(ok & np.isfinite(score), score, -np.inf); o = np.argsort(-s, axis=1, kind="stable")[:, :top].astype("int32"); v = np.take_along_axis(s, o, 1); return np.where(np.isfinite(v), o, -1).astype("int32")


class M(C.Structure):
    _fields_ = [(k, C.c_void_p) for k in ("O", "L", "C", "F", "adj", "tk", "v20", "a14", "a22", "hi22", "ma100", "smp", "r5", "nobuy", "nosell", "tr", "br")] + [("N", C.c_int)]


def lib():
    so, c = ME / "data/core.so", ME / "core.c"
    if not so.exists() or so.stat().st_mtime < c.stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(c), "-lm"], check=True)
    return C.CDLL(str(so))


def P(x):
    assert x.flags.c_contiguous; return x.ctypes.data_as(C.c_void_p)
d = C.c_double


class Sim:
    """Holds the arrays the C code reads, so they stay alive."""
    def __init__(s, D):
        s.L = lib(); s.D = D; F = pd.DataFrame(D["C"]).ffill().to_numpy("float32"); s.a = {k: np.ascontiguousarray(D[k], "float32") for k in ("O", "L", "C", "adj", "tk", "v20", "a14", "a22", "hi22", "ma100", "smp", "r5")}; s.a["F"] = np.ascontiguousarray(F)
        s.a |= {k: np.ascontiguousarray(D[k], "uint8") for k in ("nobuy", "nosell", "tr")}; s.a["br"] = np.nan_to_num(D["br"]).astype("float64"); s.T, s.N = D["C"].shape; s.m = M(**{k: v.ctypes.data for k, v in s.a.items()}, N=s.N); s.none = np.zeros(s.T, "uint8"); s.g = np.ascontiguousarray(D["gate"], "uint8")

    def leaders(s, v, a, cand, W=None, on=None, cx=1., const=True, sized=True):
        q, g, K, f, st, tl = v; out = np.zeros(s.T); s.L.leaders(C.byref(s.m), int(a), s.T, P(cand), cand.shape[1], P(s.g[g]), d(q), K, f, d(st), d(tl), d(cx), int(const), int(sized), P(out), P(W) if W is not None else None, P(on.astype("uint8") if on is not None else s.none)); return out

    def neural(s, v, a, rk, tp, W=None, on=None, cx=1., const=True, sized=True):
        i, K, mu, g = v; out = np.zeros(s.T); s.L.neural(C.byref(s.m), int(a), s.T, int(a), P(rk[i]), P(tp[i]), tp[i].shape[1], P(s.g[g]), K, mu, d(cx), int(const), int(sized), P(out), P(W) if W is not None else None, P(on.astype("uint8") if on is not None else s.none)); return out

    def account(s, a, W, rate, cap=CAP, const=True, cx=1., band=.01, cmax=.10, lag=0, slip=0., pnl=False, b=None):
        out, turn, inv = np.zeros(s.T), np.zeros(s.T), np.zeros(s.T); H = np.zeros((s.T, s.N), "float32"); Q = np.zeros((s.T, s.N)) if pnl else None; W = np.ascontiguousarray(W, "float64"); rate = np.ascontiguousarray(rate, "float64")
        s.L.account(C.byref(s.m), int(a), b or s.T, P(W), P(rate), d(cap), int(const), d(cx), d(band), d(cmax), lag, d(slip), P(out), P(turn), P(inv), P(H), P(Q) if pnl else None); return dict(ret=out, turn=turn, inv=inv, H=H, pnl=Q)


def rates(days, share=.8):
    r = pd.read_csv(R19 / "idx52w/data/IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]; r = r.reindex(days, method="ffill").to_numpy() / 100 * share
    return r * np.r_[1, np.diff(days.values).astype("timedelta64[D]").astype(int)] / 365


def stat(r, days, y0=2011):
    r = pd.Series(r, days); r = r[r.index.year >= y0]; e = (1 + r).cumprod(); yrs = (r.index[-1] - r.index[0]).days / 365.25; y = (100 * ((1 + r).groupby(r.index.year).prod() - 1)).round(1)
    dd = (e / e.cummax().clip(lower=1) - 1).min(); g = lambda s: ((1 + s).prod() ** (1 / (len(s) / 243.)) - 1) * 100
    best = y.sort_values(ascending=False).index; ex1 = r[r.index.year != best[0]]; ex2 = r[~r.index.year.isin(best[:2])]
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / yrs) - 1), 1), sharpe=round(r.mean() / r.std() * 243 ** .5, 2), dd=round(-100 * dd, 1), ex1=round(g(ex1), 1), ex2=round(g(ex2), 1), years=" ".join(f"{v:.0f}" for v in y))


LV = list(itertools.product((.85, .90, .95), range(6), (5, 7, 10, 15), (0, 1), (3., 5.), (2.5, 3., 4.)))        # q, gate, slots, filter, stop, trail
NV = list(itertools.product((0, 1), (3, 5, 8, 10, 15), (2, 4), (0, 2)))                                          # score, K, mult, gate index

"""Arrays, engine and small statistics shared by the tests of this lab. D('new') = repaired price table."""
import ctypes as C, pathlib, subprocess, sys, itertools
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; d = C.c_double
KEYS = ("O", "L", "C", "F", "adj", "tk", "v20", "a14", "a22", "hi22", "ma100", "smp", "r5"); BK = ("nobuy", "nosell", "tr")
class M(C.Structure): _fields_ = [(k, C.c_void_p) for k in KEYS + BK + ("br",)] + [("N", C.c_int)]
P = lambda x: None if x is None else x.ctypes.data_as(C.c_void_p); arr = np.ascontiguousarray
LV = list(itertools.product((.85, .90, .95), range(6), (5, 7, 10, 15), (0, 1), (3., 5.), (2.5, 3., 4.)))        # q, gate, slots, filter, stop, trail
def order(score, ok, top):
    s = np.where(ok & np.isfinite(score), score, -np.inf); o = np.argsort(-s, axis=1, kind="stable")[:, :top].astype("int32"); v = np.take_along_axis(s, o, 1); return arr(np.where(np.isfinite(v), o, -1), "int32")
def ranks(score, ok): return arr(pd.DataFrame(np.where(ok, score, np.nan)).rank(axis=1, ascending=False, method="first").fillna(0).to_numpy("int32"))
class D:
    def __init__(s, which="new"):
        so, c = ME / "data/eng.so", ME / "eng.c"
        if not so.exists() or so.stat().st_mtime < c.stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(c), "-lm"], check=True)
        s.lib = C.CDLL(str(so)); p = ME / "data" / which; s.g = lambda k: np.load(p / f"{k}.npy", mmap_mode="r"); s.path = p
        s.a = {k: s.g(k) for k in KEYS + BK}; s.br = np.nan_to_num(np.array(s.g("br"))).astype("float64"); s.days = pd.DatetimeIndex(s.g("days")); s.names = [str(x) for x in s.g("names")]; s.T, s.N = s.a["C"].shape
        s.m = M(**{k: v.ctypes.data for k, v in s.a.items()}, br=s.br.ctypes.data, N=s.N); s.gate = arr(s.g("gate"), "uint8"); s.yr = s.days.year.to_numpy(); r = pd.read_csv(RR / "round19/idx52w/data/IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]
        s.rate = arr(r.reindex(s.days, method="ffill").to_numpy() / 100 * .8 * np.r_[1, np.diff(s.days.values).astype("timedelta64[D]").astype(int)] / 365, "float64"); s.none = np.zeros(s.T, "uint8")
    def at(s, x): return int(s.days.searchsorted(pd.Timestamp(x)))
    def ser(s, r): return pd.Series(r, s.days)
    def account(s, W, a="2010-01-01", cap=1e8, cx=1., band=.01, bandn=None, edge=0, cmax=.10, lag=0, ok=None, H=False):
        out, turn, inv = (np.zeros(s.T) for _ in range(3)); h = np.zeros((s.T, s.N), "float32") if H else None; W = arr(W, "float64"); ok = None if ok is None else arr(ok, "uint8")
        s.lib.account(C.byref(s.m), s.at(a), s.T, P(W), P(s.rate), d(cap), d(cx), d(band), d(band if bandn is None else bandn), edge, d(cmax), lag, P(ok), P(out), P(turn), P(inv), P(h)); return dict(ret=s.ser(out), turn=turn, inv=inv, H=h)
    def weekly(s, rank, top, K, keep, gate=0, off=0, a="2010-01-01", cx=1., sized=0, labq=1, veto=None, W=None, on=None, every=5, WI=None):
        out, turn = np.zeros(s.T), np.zeros(s.T); a = s.at(a); rank, top = arr(rank), arr(top); veto = None if veto is None else arr(veto, "uint8"); on = s.none if on is None else arr(on, "uint8")
        s.lib.weekly(C.byref(s.m), a, s.T, a + off, every, P(rank), P(top), top.shape[1], P(s.gate[gate]), K, keep, d(cx), sized, labq, P(veto), P(out), P(W), P(on), P(turn), P(WI)); return dict(ret=s.ser(out), turn=turn)
    def leaders(s, v, cand, a="2009-12-01", cx=1., sized=0, veto=None, W=None, on=None, WI=None):
        q, g, K, fl, st, tl = v; out, turn = np.zeros(s.T), np.zeros(s.T); veto = None if veto is None else arr(veto, "uint8"); on = s.none if on is None else arr(on, "uint8")
        s.lib.leaders(C.byref(s.m), s.at(a), s.T, P(cand), cand.shape[1], P(s.gate[g]), d(q), K, fl, d(st), d(tl), d(cx), sized, P(veto), P(out), P(W), P(on), P(turn), P(WI)); return dict(ret=s.ser(out), turn=turn)
def st(r, base=None, y0="2011"):
    """cagr, sharpe, fall, and the yearly return after scaling the series to the volatility of base (equal risk)."""
    r = r[y0:]; e = (1 + r).cumprod(); n = (r.index[-1] - r.index[0]).days / 365.25; z = dict(cagr=100 * (e.iloc[-1] ** (1 / n) - 1), sh=r.mean() / r.std() * 243 ** .5, dd=-100 * (e / np.maximum(e.cummax(), 1) - 1).min())
    if base is not None: b = base[y0:]; x = (1 + r * b.std() / r.std()).prod(); z |= dict(eq=100 * (x ** (1 / n) - 1), dsh=z["sh"] - b.mean() / b.std() * 243 ** .5)
    return z
def yrs(r, y0="2011"): r = r[y0:]; return " ".join(f"{100 * v:.0f}" for v in (1 + r).groupby(r.index.year).prod() - 1)
def line(n, r, base=None, y0="2011", years=True):
    z = st(r, base, y0); print(f"{n:34s} {z['cagr']:5.1f}% Sh {z['sh']:.2f} DD {z['dd']:4.1f}" + (f" | dSh {z['dsh']:+.2f} eq.risk {z['eq']:5.1f}%" if base is not None else "") + (" | " + yrs(r, y0) if years else ""), flush=True); return z
def trials(tag, n, what):
    with open(ME / "trials.csv", "a") as f:
        if f.tell() == 0: f.write("step,versions,what\n")
        f.write(f"{tag},{n},\"{what}\"\n")

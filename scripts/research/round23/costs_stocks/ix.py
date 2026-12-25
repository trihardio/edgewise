"""IDX side: one simulator (acc.c) for old and new forms. X(): arrays; run(): one account; stat/show/gap: numbers from 3 January 2011 to 21 December 2026."""
import ctypes as C, os, pathlib, subprocess
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data" / os.environ.get("IXD", "ix"); d_ = C.c_double
class M(C.Structure): _fields_ = [(k, C.c_void_p) for k in ("F", "adj", "tk", "v20", "nobuy", "nosell", "tr")] + [("N", C.c_int)]
P = lambda x: None if x is None else x.ctypes.data_as(C.c_void_p); A = np.ascontiguousarray
_so, _c = ME / "data/acc.so", ME / "acc.c"
if not _so.exists() or _so.stat().st_mtime < _c.stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(_so), str(_c), "-lm"], check=True)
L = C.CDLL(str(_so)); g = lambda k: np.load(D / f"{k}.npy", mmap_mode="r")
O, F, adj, tk, v20 = (np.array(g(k), "float32") for k in ("O", "F", "adj", "tk", "v20")); nobuy, nosell, tr = (np.array(g(k), "uint8") for k in ("nobuy", "nosell", "tr"))
rate = np.array(g("rate"), "float64"); days = pd.DatetimeIndex(g("days")); names = g("names"); T, N = O.shape; yr = days.year.to_numpy(); b0 = int(days.searchsorted(pd.Timestamp("2011-01-01"))); i0 = yr >= 2011; YRS = range(2011, 2027)
m = M(*[x.ctypes.data for x in (F, adj, tk, v20, nobuy, nosell, tr)], N)
CPX = np.nan_to_num(tk / F, nan=.02, posinf=.02)          # one tick as a share of the last price, known at the close
def W(n, cx=1): return np.array(g(f"W_{n}_{cx:.0f}"), "float64")
def run(w, band=.01, rt=None, cap=1e8, cx=1., tc=1., cmax=.10, edge=0., xb=None, xs=None, H=False, mm=None):
    """band: number, one value a day, or a T x N table (row t is used for the orders of t+1)"""
    b = np.asarray(band, "float32"); b = b[:, None] if b.ndim == 1 else b; b = A(np.broadcast_to(b, (T, N))); o = [np.zeros(T) for _ in range(5)]; h = np.zeros((T, N), "float32") if H else None; r = rate if rt is None else A(rt, "float64")
    L.account(C.byref(mm or m), P(O if xb is None else xb), P(O if xs is None else xs), b0, T, P(A(w, "float64")), P(r), P(b), d_(cap), d_(cx), d_(tc), d_(cmax), d_(edge), *[P(x) for x in o], P(h)); return dict(zip(("ret", "turn", "inv", "fee", "tick"), o)) | dict(H=None if h is None else np.nan_to_num(h))
sh = lambda r: r.mean() / r.std() * 243 ** .5
def stat(q):
    r = (q["ret"] if isinstance(q, dict) else q)[i0]; e = np.cumprod(1 + r); n = len(r) / 243; y = {Y: np.prod(1 + r[yr[i0] == Y]) - 1 for Y in YRS}; b = max(y, key=y.get)
    return dict(cagr=100 * (e[-1] ** (1 / n) - 1), log=100 * np.log(e[-1]) / n, sh=sh(r), xsh=sh(r - rate[i0]), dd=100 * (1 - e / np.maximum.accumulate(np.maximum(e, 1))).max(), ex1=100 * ((e[-1] / (1 + y[b])) ** (1 / (n - 1)) - 1), y=y)
def show(n, q, years=True):
    z = stat(q); s = f"{n:44s} {z['cagr']:5.1f}% Sh {z['sh']:.2f} x{z['xsh']:.2f} DD {z['dd']:4.1f} ex1 {z['ex1']:5.1f}"
    if isinstance(q, dict): s += f" | t/o {q['turn'][i0].mean() * 243:4.1f} fee {100 * q['fee'][i0].mean() * 243:4.1f} tick {100 * q['tick'][i0].mean() * 243:4.1f} inv {q['inv'][i0].mean():.2f}"
    print(s + (" | " + " ".join(f"{100 * v:.0f}" for v in z["y"].values()) if years else ""), flush=True); return z
def gap(q, b, n=1000, k=20):
    """gain of q over b at equal swings: points a year, t of the daily gap, share of block redraws without a gain, years better"""
    r, b = ((x["ret"] if isinstance(x, dict) else x)[i0] for x in (q, b)); x = r * b.std() / r.std(); d = x - b; K = len(r); rng = np.random.default_rng(3); i = (rng.integers(0, K - k, (n, K // k))[:, :, None] + np.arange(k)).reshape(n, -1); s = lambda v: v[i].mean(1) / v[i].std(1); y = yr[i0]
    c = lambda v: 100 * (np.prod(1 + v) ** (243 / K) - 1); yb = sum(np.prod(1 + x[y == Y]) > np.prod(1 + b[y == Y]) for Y in YRS); return dict(eq=c(x) - c(b), dsh=sh(r) - sh(b), t=d.mean() / d.std() * K ** .5, nog=np.mean(s(r) <= s(b)), better=yb)
fg = lambda z: f"eq {z['eq']:+5.1f} dSh {z['dsh']:+.2f} t {z['t']:4.1f} no gain {z['nog']:.0%} better {z['better']}/16"
def rolling(Rs, first=2013, rf=None):
    """Rs: versions x days. Each January the version with the best Sharpe over bills on all earlier years; the first version is the old form, used before `first`."""
    e = np.asarray(Rs) - rate; pk = np.zeros(T, int); ch = {}
    for Y in range(first, 2027): i = (yr >= 2011) & (yr < Y); ch[Y] = int(np.argmax([sh(x[i]) for x in e])); pk[yr == Y] = ch[Y]
    return pk, ch
def trials(tag, n, what):
    with open(ME / "trials.csv", "a") as f:
        if f.tell() == 0: f.write("step,versions,what\n")
        f.write(f"{tag},{n},\"{what}\"\n")
if __name__ == "__main__":      # check: equal to the reviewer's engine
    for n, b, k in (("vote", .01, {}), ("three", .02, dict(rt=0 * rate, cmax=1 / 3 + 1e-9))):
        for cx in (1, 2):
            q = run(W(n, cx), b, cx=cx, **k); ref = np.array(g(f"r_{n}_{cx}")); assert np.abs(q["ret"][b0:] - ref[b0:]).max() < 1e-6, np.abs(q["ret"] - ref)[b0:].max(); show(f"{n} cx{cx}", q)
        for nm, kk in (("no costs", dict(cx=0.)), ("no tick", dict(tc=0.)), ("half tick", dict(tc=.5))): show(f"{n} {nm}", run(W(n), b, **kk, **k))

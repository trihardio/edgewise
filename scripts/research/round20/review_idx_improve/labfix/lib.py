"""Python side of sim.c: load the arrays once (memory-mapped), describe a book as sleeves, run it, measure it."""
import ctypes, pathlib, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data/np"; SO = ME / "data/sim.so"
if not SO.exists() or SO.stat().st_mtime < max((ME / f).stat().st_mtime for f in ("sim.c", "vote.c")): subprocess.run(["cc", "-O3", "-ffp-contract=off", "-shared", "-fPIC", "-o", str(SO), str(ME / "sim.c"), "-lm"], check=True)
LIB = ctypes.CDLL(str(SO)); LIB.run.restype = LIB.runw.restype = ctypes.c_long; PD = ctypes.POINTER(ctypes.c_double); VP = ctypes.c_void_p
LONGS = "T N S t0 lag tr_n uniq trim seed".split(); DBL = "cap k adv sadv smax gmax cmax imp pskip bdd bmul pband pc minfill wcap maxnew".split()
PTR = "O H L C R tick v20 a14 r ara nosell tr grp score ex mult K wt stop trail tcap rate pshare pret expo eq inv turn npos gold trades".split()
class Args(ctypes.Structure): _fields_ = [(k, ctypes.c_long) for k in LONGS] + [(k, ctypes.c_double) for k in DBL] + [(k, VP) for k in PTR] + [("maxtr", ctypes.c_long), ("wout", VP), ("wscale", VP), ("W", VP), ("band", ctypes.c_double), ("minw", ctypes.c_double)]
import os; CUT = os.environ.get("CUT"); _m = {}
def m(n):
    if n == 'R' and os.environ.get('FIX'): n = 'Rq'                          # the true quoted price (reviewer)
    if n not in _m:
        _m[n] = np.load(D / f"{n}.npy", mmap_mode="r")
        if CUT and _m[n].shape[0] == len(IDX): a = np.array(_m[n]); c = int(CUT); a[c + 1:] = a[np.random.default_rng(5).integers(0, c, len(a) - c - 1)]; _m[n] = a          # causality test: everything after session CUT is scrambled
    return _m[n]
IDX = pd.DatetimeIndex(np.load(D / "idx.npy")); COLS = np.load(D / "cols.npy"); T, N = len(IDX), len(COLS); YR = IDX.year.to_numpy()
at = lambda d: int(IDX.searchsorted(pd.Timestamp(d)))


def sleeve(score, ex, K, wt=1., stop=0., trail=0., tcap=0, mult=None): return dict(score=score, ex=ex, K=K, wt=wt, stop=stop, trail=trail, tcap=tcap, mult=mult)


def run(sl, start="2010-01-01", cap=1e8, k=1., lag=0, adv=.05, sadv=0., smax=1., gmax=1., cmax=1., grp=None, imp=0., pskip=0., seed=0, bdd=0., bmul=1., tranches=1, uniq=0, trim=0, expo=None, rate=None, pshare=None, pret=None, pband=.02, pc=.003, minfill=.1, wcap=1., maxnew=0, full=False, wout=None, wscale=1., W=None, band=.01, minw=.005):
    """sl: list of sleeve(...), or [] with W = target weights (the vote book). wout collects the weights held, times wscale. Scalars or arrays of length T for K, wt, stop, trail, tcap, expo, rate, pshare, pret. Returns daily returns (and details)."""
    S = len(sl); ar = lambda v, t="float64": np.ascontiguousarray(np.broadcast_to(np.asarray(v, t), (T,)), t); keep = []; a = Args(); g = lambda x: (keep.append(x), x.ctypes.data_as(VP))[1]
    for n, v in dict(T=T, N=N, S=S, t0=at(start), lag=lag, tr_n=tranches, uniq=uniq, trim=trim, seed=seed, cap=cap, k=k, adv=adv, sadv=sadv, smax=smax, gmax=gmax, cmax=cmax, imp=imp, pskip=pskip, bdd=bdd, bmul=bmul, pband=pband, pc=pc, minfill=minfill, wcap=wcap, maxnew=maxnew).items(): setattr(a, n, v)
    for n in "O H L C R tick v20 a14 r ara nosell tr".split(): setattr(a, n, g(m(n)))
    a.grp = g(np.ascontiguousarray(grp, "int16")) if grp is not None else None
    pp = lambda xs: g(np.array([0 if x is None else g(x).value for x in xs], "uint64"))
    a.score = pp([np.ascontiguousarray(s["score"], "float32") for s in sl]); a.ex = pp([np.ascontiguousarray(s["ex"], "uint8") for s in sl]); a.mult = pp([None if s["mult"] is None else np.ascontiguousarray(s["mult"], "float32") for s in sl])
    if sl: a.K = g(np.concatenate([ar(s["K"], "int32") for s in sl])); [setattr(a, n, g(np.concatenate([ar(s[n]) for s in sl]))) for n in ("wt", "stop", "trail", "tcap")]
    for n, v, z in (("rate", rate, 0.), ("pshare", pshare, 0.), ("pret", pret, 0.), ("expo", expo, 1.)): setattr(a, n, g(ar(z if v is None else v)))
    o = {n: np.zeros(T) for n in ("eq", "inv", "turn", "npos", "gold")}; [setattr(a, n, g(v)) for n, v in o.items()]; tr = np.zeros((40000, 8)); a.trades = g(tr); a.maxtr = len(tr)
    a.wout = None if wout is None else wout.ctypes.data_as(VP); a.wscale = g(ar(wscale)); a.band, a.minw = band, minw
    if W is not None: a.W = g(np.ascontiguousarray(W, "float32"))
    n = (LIB.run if W is None else LIB.runw)(ctypes.byref(a)); t0 = at(start); e = o["eq"][t0:]; r = pd.Series(e / np.r_[cap, e[:-1]] - 1, IDX[t0:])
    if not full: return r
    t = pd.DataFrame(tr[:n], columns="s j tin tout paid got e0 why".split()); t["ret"] = t.got / t.paid - 1; t["pnl"] = (t.got - t.paid) / t.e0
    return r, t, pd.DataFrame({x: o[x][t0:] for x in ("inv", "turn", "npos", "gold")}, IDX[t0:])


def dd(r): e = np.cumprod(1 + r.to_numpy()); return -(e / np.maximum.accumulate(np.r_[1., e])[1:] - 1).min() * 100
def cagr(r): return 100 * ((1 + r).prod() ** (243 / len(r)) - 1)
def ulcer(r): e = np.cumprod(1 + r.to_numpy()); return 100 * np.sqrt(np.mean((e / np.maximum.accumulate(np.r_[1., e])[1:] - 1) ** 2))
def st(r): return dict(cagr=round(cagr(r), 1), sh=round(r.mean() / r.std() * 243 ** .5, 2), dd=round(dd(r), 1), mar=round(cagr(r) / dd(r), 2), ulc=round(ulcer(r), 1))
def years(r): return {int(y): int(round(v)) for y, v in (100 * ((1 + r).groupby(r.index.year).prod() - 1)).items()}
def show(n, r, y=True): s = st(r); print(f"{n:44s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} DD {s['dd']:4.1f} MAR {s['mar']:.2f} ulc {s['ulc']:4.1f}" + (" | " + " ".join(f"{v:+d}" for v in years(r).values()) if y else ""), flush=True)


# ── the round 19 rules as sleeves ──
EX = {}
def exitf(tm=None, ma="ma100"):
    if (tm, ma) not in EX:
        C = m("C"); x = np.zeros((T, N), bool)
        with np.errstate(invalid="ignore"):
            if tm: x |= C < m("h22") - tm * m("a22")
            if ma: x |= C < m(ma)
        EX[tm, ma] = x.astype("uint8")
    return EX[tm, ma]
def leaders(q=.9, gate=.4, K=10, nc=True, stop=5., tm=2.5, wt=1., mult=None):
    C = m("C")
    with np.errstate(invalid="ignore"):
        s = (m("ma50") > m("ma200")) & (C > m("ma50")) & m("U") & (m("hi") >= .95) & (m("rsm") >= q) & (m("br") > gate)[:, None]
        if nc: s &= m("r5") < .2
    return sleeve(np.where(s, m("rsm"), np.nan).astype("float32"), exitf(tm), K, wt, stop, mult=mult)
RK = {}
def neural(sc="netsm", K=10, keep=4., gate=.4, every=5, off=0, wt=1., mult=None):
    """Weekly ranking: sell what left the best keep*K, buy only from the best K."""
    if sc not in RK: RK[sc] = pd.DataFrame(m(sc)).rank(axis=1, ascending=False, method="first").to_numpy("float32")
    r = RK[sc]; day = ((np.arange(T) - at("2010-01-01") - off) % every == 0) & (np.isfinite(r).sum(1) >= 2 * K)
    with np.errstate(invalid="ignore"): s = (r <= K) & (day & (m("br") > gate))[:, None]; x = ~(r <= keep * K) & day[:, None]
    return sleeve(np.where(s, m(sc), np.nan).astype("float32"), x.astype("uint8"), K, wt, mult=mult)
def trend(rank="mom", K=10, ex=3, vs=False, gate=.5, wt=1.):
    C = m("C")
    with np.errstate(invalid="ignore"): s = (m("ma50") > m("ma200")) & (C > m("ma50")) & m("U") & (m("m252") > .25) & (m("brl") > gate)[:, None] & np.isfinite(m("trs")); calm = -m("a14") / C
    p = lambda x: pd.DataFrame(np.where(s, x, np.nan)).rank(axis=1, pct=True).to_numpy("float32"); v = {"mom": lambda: p(m("trs")), "calm": lambda: p(calm), "sum": lambda: p(m("trs")) + p(calm)}[rank]()
    cp, tm, ma = {0: (60, 3., None), 1: (126, 4., "ma100"), 2: (250, 5., "ma200"), 3: (250, None, "ma100")}[ex]
    return sleeve(v, exitf(tm, ma), K, wt, 3., tcap=cp, mult=np.clip(.03 / (m("a14") / C), 0, 1.5).astype("float32") if vs else None)
def event(P="P", H="H8", K=20, wt=1., S=True):
    e = m(f"E_{P}").astype("float32"); s = np.where(e > 0, 3, np.nan); x = np.zeros((T, N), "uint8"); x |= m(f"X_{P}") * 0
    out = [sleeve(np.where(e > 0, 1, np.nan).astype("float32"), np.zeros((T, N), "uint8"), K, wt, trail=.25, tcap=90)]
    for n in (["S"] if S else []) + [H]: out.append(sleeve(np.where(m(f"E_{n}") > 0, 1, np.nan).astype("float32"), m(f"X_{n}"), K, wt, tcap=60))
    return out

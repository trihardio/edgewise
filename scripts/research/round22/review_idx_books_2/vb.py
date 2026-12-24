"""Reviewer's rebuild of 'IDX Vote Book, one session sooner' and 'Neural Three on five weekdays', from the claim text."""
import ctypes as C, importlib.util, pathlib, sys
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RES = ME.parents[1]; d_ = C.c_double
TAB = {"rev": RES / "round20/review_idx_improve", "new": RES / "round22/idx_dead/data/mirror/new/scripts/research/round20/review_idx_improve"}
sp = importlib.util.spec_from_file_location("core20", TAB["rev"] / "core.py"); core = importlib.util.module_from_spec(sp); sp.loader.exec_module(core)
LV, NV = core.LV, core.NV; BANDS = np.arange(.01, .0501, .005)
KEYS = ("O", "L", "C", "F", "adj", "tk", "v20", "a14", "a22", "hi22", "ma100", "smp", "r5", "nobuy", "nosell", "tr", "br")
class M(C.Structure): _fields_ = [(k, C.c_void_p) for k in KEYS] + [("N", C.c_int)]
class S(C.Structure): _fields_ = [(k, C.c_int) for k in ("fam", "K", "filt", "mult", "cst", "sized", "off")] + [(k, d_) for k in ("q", "stop", "trail", "cx", "cap")]
L = C.CDLL(str(ME / "data/vb.so")); P = lambda x: None if x is None else x.ctypes.data_as(C.c_void_p); A = np.ascontiguousarray


class Table:
    """One price table with its signals. nets: list of files whose mean percentile is the net score."""
    def __init__(s, tab="rev", nets=("lab",), end="2026-12-21"):
        core.ME = TAB[tab]; D = core.load(); s.D = D; k = D["days"].searchsorted(pd.Timestamp(end), "right"); s.days = D["days"][:k]; s.T, s.N = int(k), D["C"].shape[1]; s.names = D["names"]; s.yr = s.days.year.to_numpy()
        z = np.load(TAB[tab] / "data/panel.npz"); s.vw = A(z["vw"][:k], "float32"); s.src = z["src"][:k]
        F = pd.DataFrame(D["C"][:k]).ffill().to_numpy("float32"); s.a = {q: A(D[q][:k], "float32") for q in ("O", "L", "C", "adj", "tk", "v20", "a14", "a22", "hi22", "ma100", "smp", "r5")} | {"F": A(F)}
        s.a |= {q: A(D[q][:k], "uint8") for q in ("nobuy", "nosell", "tr")}; s.a["br"] = np.nan_to_num(D["br"][:k]).astype("float64"); s.m = M(**{q: v.ctypes.data for q, v in s.a.items()}, N=s.N); s.gate = A(D["gate"][:, :k], "uint8"); s.pool = D["pool"][:k]
        net = np.mean([np.load((ME / "data" if n[:4] == "new_" else TAB[tab] / "data") / f"net_{n}.npy", mmap_mode="r")[:k] for n in nets], axis=0); n = np.where(s.pool, net, np.nan); SC = [n, .75 * n + .25 * s.a["smp"]]; s.score = SC
        s.rk = [A(pd.DataFrame(x).rank(axis=1, ascending=False, method="first").fillna(0).to_numpy("int32")) for x in SC]; s.tp = [A(core.order(x, s.pool, 15)) for x in SC]; s.cand = A(core.order(s.a["smp"], D["lead"][:k], 60)); s.at = lambda x: int(s.days.searchsorted(pd.Timestamp(x)))
        s.rate = A(core.rates(s.days), "float64"); s.a0, s.w0, s.b0 = s.at("2006-06-01"), s.at("2010-01-01"), s.at("2011-01-01")
    def voter(s, fam, v, off=0, W=None, HD=None, on=None, w=1., cx=1., cst=1, sized=1, start=None, cap=1e8):
        out = np.zeros(s.T); on = np.zeros(s.T, "uint8") if on is None else A(on, "uint8")
        if fam: i, K, mu, g = v; p = S(1, K, 0, mu, cst, sized, s.w0 + off, 0, 0, 0, cx, cap); c, r, a = s.tp[i], s.rk[i], start or s.w0
        else: q, g, K, f, st, tl = v; p = S(0, K, f, 0, cst, sized, 0, q, st, tl, cx, cap); c, r, a = s.cand, None, start or s.a0
        L.voter(C.byref(s.m), C.byref(p), a, s.T, P(c), c.shape[1], P(r), P(s.gate[g]), P(out), P(W), P(HD), P(on), d_(w)); return out
    def account(s, W, band=.01, rate=None, a=None, cap=1e8, cst=1, cx=1., cmax=.10, lag=0, slip=0., px=None, pnl=False, hold=False):
        o, tu, iv = np.zeros(s.T), np.zeros(s.T), np.zeros(s.T); band = A(np.broadcast_to(band, s.T), "float64"); rate = s.rate if rate is None else A(rate, "float64"); Q = np.zeros((s.T, s.N)) if pnl else None; H = np.zeros((s.T, s.N), "float32") if hold else None
        X = s.a["O"] if px is None else px; L.account(C.byref(s.m), P(X), a or s.b0, s.T, P(A(W, "float64")), P(rate), P(band), d_(cap), cst, d_(cx), d_(cmax), lag, d_(slip), P(o), P(tu), P(iv), P(H), P(Q)); return dict(ret=o, turn=tu, inv=iv, pnl=Q, H=H)


def pick(yr, X, top, lo):
    o = {}
    for Y in range(2010, 2027):
        i = np.arange(lo, np.searchsorted(yr, Y))
        if len(i) > 100: r = X[:, i]; o[Y] = np.argsort(-(r.mean(1) / (r.std(1) + 1e-12)), kind="stable")[:top]
    return o


class Book:
    """Voters, yearly choice, and the nets of planned (PL) and held (HD) weights. offs: neural start days."""
    def __init__(s, t, offs=range(5), cx=1., cst=1, scored_sized=0, l0=None, cap=1e8):
        s.t, s.offs = t, list(offs); k = dict(cx=cx, cst=cst, cap=cap); l0 = l0 or t.a0
        s.RL = np.stack([t.voter(0, v, sized=scored_sized, start=l0, **k) for v in LV]); s.RN5 = np.stack([[t.voter(1, v, off=o, sized=scored_sized, **k) for o in range(5)] for v in NV]); s.RN = s.RN5[:, s.offs].mean(1)
        s.PLk, s.PNk = pick(t.yr, s.RL, 40, l0), pick(t.yr, s.RN, 20, t.w0); s.PNk.setdefault(2010, np.arange(40)); s.k = k; s.nets()
    def nets(s):
        t = s.t; s.W = {}
        for fam, V, pk in ((0, LV, s.PLk), (1, NV, s.PNk)):
            PL, HD = np.zeros((t.T, t.N)), np.zeros((t.T, t.N))
            for n in sorted(set(np.concatenate(list(pk.values())))):
                # the target at the last close of a year is what next year's voters plan, so years switch one session early
                yy = np.r_[t.yr[1:], t.yr[-1]]; on = np.isin(yy, [Y for Y in pk if n in pk[Y]])
                for o in (s.offs if fam else [0]): t.voter(fam, V[n], off=o, W=PL, HD=HD, on=on, w=1 / len(s.offs) if fam else 1., start=t.at("2009-06-01") if not fam else None, **s.k)
            z = np.array([len(pk[Y]) if Y in pk else 1 for Y in yy])[:, None]; s.W[fam] = (PL / z, HD / z)
    def target(s, plan=True, a=.5, floor=.015, x=1.25):
        i = 0 if plan else 1; W = a * s.W[0][i] + (1 - a) * s.W[1][i]; W = np.where(W < floor, 0, W); return W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]


def exsharpe(r, rf): e = r - rf; return e.mean() / e.std() * 243 ** .5
def bandrun(t, W, **k):
    """Every fixed band, and the band chosen each January on all earlier years (1% in the first two)."""
    R = np.stack([t.account(W, b, **k)["ret"] for b in BANDS]); b = np.full(t.T, .01); ch = {}
    for Y in range(2013, 2027): i = (t.yr >= 2011) & (t.yr < Y); ch[Y] = BANDS[np.argmax([exsharpe(r[i], t.rate[i]) for r in R])]; b[t.yr == Y] = ch[Y]
    return R, b, ch
def show(n, q, t, y=True):
    r = q["ret"] if isinstance(q, dict) else q; z = core.stat(r, t.days); i = t.yr >= 2011
    print(f"{n:46} {z['cagr']:5} Sh {z['sharpe']:4} xSh {exsharpe(r[i], t.rate[i]):.2f} DD {z['dd']:4} ex1 {z['ex1']:5} ex2 {z['ex2']:5}" + (f" t/o {q['turn'][i].mean() * 243:4.1f} inv {q['inv'][i].mean():.2f}" if isinstance(q, dict) else "") + (f" | {z['years']}" if y else ""), flush=True); return z

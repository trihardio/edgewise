"""Python side of am.c: panels, the random formula grammar, threaded scoring, books made of many formulas, statistics, trial log."""
import csv, ctypes, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, pandas as pd  # noqa: E402
ME = Path(__file__).resolve().parent; SO = ME / "data/am.so"
if not SO.exists() or SO.stat().st_mtime < (ME / "am.c").stat().st_mtime: t_ = f"{SO}.{os.getpid()}"; subprocess.run(["cc", "-O3", "-shared", "-fPIC", "-o", t_, str(ME / "am.c"), "-lm"], check=True); os.replace(t_, SO)
LIB = ctypes.CDLL(str(SO)); VP, L = ctypes.c_void_p, ctypes.c_long
OPS = "TERM MEAN STD DELTA ZS TSR EWM AMAX AMIN DELAY SKEW CORR BETA ADD SUB MUL GATE RANK NEU SOFF SFLIP SPICK ABS NEG MAXR MINR NEUK".split(); O = {k: i for i, k in enumerate(OPS)}
class CP(ctypes.Structure): _fields_ = [("T", L), ("N", L), ("K", L), ("X", VP), ("net", VP), ("state", VP), ("side", VP), ("vol", VP), ("znet", VP), ("off", VP), ("ui", VP), ("perm", VP), ("R", L), ("buy", VP), ("sell", VP), ("bench", VP)]
ptr = lambda a: a.ctypes.data_as(VP)  # noqa: E731


class Panel:
    """end: first day the panel does not contain. top: members a day. R: shuffled copies of the returns, coins swapped inside the universe for 91 days at a time."""
    def __init__(s, name="crypto", end="2026-12-01", R=0, seed=1, top=150):
        D = ME / "data" / name; idx = pd.DatetimeIndex(np.load(D / "idx.npy")); T = int(idx.searchsorted(pd.Timestamp(end))); s.idx, s.D, s.T = idx[:T], D, T
        s.names = pd.read_csv(D / "names.csv").iloc[:, 0].tolist(); s.cols = pd.read_csv(D / "cols.csv").iloc[:, 0].tolist(); s.states = pd.read_csv(D / "states.csv").iloc[:, 0].tolist(); s.N, s.K = len(s.cols), len(s.names)
        cut = lambda k: np.ascontiguousarray(np.load(D / f"{k}.npy", mmap_mode="r")[..., :T])  # noqa: E731
        xf = D / f"X_{T}.npy"
        if not xf.exists(): np.save(xf, cut("X"))
        s.X = np.load(xf, mmap_mode="r"); s.net, s.state, s.side = cut("net"), cut("state"), np.load(D / "side.npy"); u = cut("uni").astype(bool)
        if top < 150: u &= cut("rank") <= top
        s.vol = np.clip(np.nan_to_num(np.array(s.X[s.names.index("vo")]), nan=.1), .01, None); s.u = u
        s.off = np.r_[0, np.cumsum(u.sum(0))].astype(np.int32); s.ui = np.nonzero(u.T)[1].astype(np.int32)
        z = np.zeros_like(s.net); z[:, 1:] = s.net[:, 1:] / s.vol[:, :-1]; s.znet = np.clip(z, -15, 15); s.R = R; B = T // 91 + 1; s.perm = np.full((max(R, 1), B, s.N), -1, np.int32); g = np.random.default_rng(seed)
        for r in range(R):
            for b in range(B):
                m = np.nonzero(u[:, b * 91:(b + 1) * 91].any(1))[0]; s.perm[r, b, m] = g.permutation(m)
        s.c = CP(T, s.N, s.K, ptr(s.X), ptr(s.net), ptr(s.state), ptr(s.side), ptr(s.vol), ptr(s.znet), ptr(s.off), ptr(s.ui), ptr(s.perm), R, None, None, None); s.W = T // 5 + 1
        if (D / "buy.npy").exists(): s.buy, s.sell = cut("buy"), cut("sell"); s.c.buy, s.c.sell = ptr(s.buy), ptr(s.sell)

    def score(s, f):
        p, mode, kk, H = f; g = np.array(p, np.int32).ravel(); gr, co = np.zeros(s.T, np.float32), np.zeros(s.T, np.float32); rn = np.zeros((s.R, s.W), np.float32) if s.R else None
        LIB.score(ctypes.byref(s.c), ptr(g), len(p), mode, kk, H, ptr(gr), ptr(co), ptr(rn) if s.R else None); return gr, co, rn

    def many(s, F, thr=4):
        G, C = np.zeros((len(F), s.T), np.float32), np.zeros((len(F), s.T), np.float32); N = np.zeros((len(F), s.R, s.W), np.float32) if s.R else None
        def one(i):
            G[i], C[i], r = s.score(F[i])
            if s.R: N[i] = r
        with ThreadPoolExecutor(thr) as ex: list(ex.map(one, range(len(F))))
        return G, C, N

    def book(s, F, coef, thr=4):
        """Sum of coef[i, t] * weights of formula i, [T][N]."""
        parts = np.array_split(np.arange(len(F)), thr); A = [np.zeros((s.T, s.N), np.float32) for _ in parts]; coef = np.ascontiguousarray(coef, np.float32)
        def one(a, ix):
            for i in ix:
                p, mode, kk, H = F[i]; g = np.array(p, np.int32).ravel(); LIB.addw(ctypes.byref(s.c), ptr(g), len(p), mode, kk, H, ptr(coef[i]), ptr(a))
        with ThreadPoolExecutor(thr) as ex: list(ex.map(one, A, parts))
        for a in A[1:]: A[0] += a
        return A[0]

    def books(s, F, coef, thr=3):
        """coef [B, formulas, T] -> B weight panels [B][T][N]. A formula with no weight anywhere is skipped."""
        coef = np.asarray(coef, np.float32); B = len(coef); use = np.nonzero(coef.any((0, 2)))[0]; parts = np.array_split(use, thr); A = [np.zeros((B, s.T, s.N), np.float32) for _ in parts]
        def one(a, ix):
            for i in ix:
                p, mode, kk, H = F[i]; g = np.array(p, np.int32).ravel(); c = np.ascontiguousarray(coef[:, i]); LIB.addmany(ctypes.byref(s.c), ptr(g), len(p), mode, kk, H, L(B), ptr(c), ptr(a))
        with ThreadPoolExecutor(thr) as ex: list(ex.map(one, A, parts))
        for a in A[1:]: A[0] += a
        return A[0]

    def null_pnl(s, W, r, k=1.):
        """Same weights, but each coin earns the return (in units of its own volatility) of the coin it was swapped with in copy r."""
        out = np.zeros(s.T); bl = np.arange(s.T) // 91
        for t in range(s.T - 1):
            i = np.nonzero(W[t])[0]; pm = s.perm[r, bl[t], i]; ok = pm >= 0; i, pm = i[ok], pm[ok]; out[t + 1] = (W[t, i] * s.vol[i, t] * s.znet[pm, t + 1]).sum()
        dW = np.abs(np.diff(W, axis=0, prepend=0)) @ s.side; out[1:] -= k * dW[:-1]; return pd.Series(out, s.idx)

    def pnl(s, W, k=1., lag=0, side=None):
        """Daily return of weights W[t] traded at the open of t+1+lag, cost on the change after drift."""
        W = np.vstack([np.zeros((1 + lag, s.N), np.float32), W[:s.T - 1 - lag]]).astype(np.float64); gross = np.einsum("tn,nt->t", W, s.net); r = np.load(s.D / "ret.npy", mmap_mode="r")[:, :s.T]
        prev = np.vstack([np.zeros(s.N), W[:-1] * (1 + np.array(r[:, :-1]).T) / (1 + gross[:-1])[:, None]]); dW = np.abs(W - prev); return pd.Series(gross - k * dW @ (s.side if side is None else side), s.idx), pd.Series(dW.sum(1), s.idx)

    def txt(s, f):
        p, mode, kk, H = f; st = []
        for op, a, b in p:
            n = OPS[op]
            if n == "TERM": st.append(s.names[a]); continue
            if n in ("CORR", "BETA"): y, x = st.pop(), st.pop(); st.append(f"{n.lower()}({x},{y},{a})")
            elif n in ("ADD", "SUB", "MUL"): y, x = st.pop(), st.pop(); st.append(f"({x}{dict(ADD='+', SUB='-', MUL='*')[n]}{y})")
            elif n == "GATE": y, x = st.pop(), st.pop(); st.append(f"({x} if {y}>0)")
            elif n == "SPICK": y, x = st.pop(), st.pop(); st.append(f"({s.states[a]}?{x}:{y})")
            elif n in ("SOFF", "SFLIP"): st.append(f"{n.lower()}({'not ' if b else ''}{s.states[a]},{st.pop()})")
            elif n == "NEU": st.append(f"neu_{s.names[a]}({st.pop()})")
            else: st.append(f"{n.lower()}{a or ''}({st.pop()})")
        return f"{st[0]} | m{mode} k{kk} H{H}"


class Grammar:
    D = (3, 5, 7, 14, 28, 60); LEVEL = {"lc", "lh", "ll", "lqv", "sz", "ag", "vo", "be", "oiq", "ls", "tta", "ttp", "sq", "am", "bs"}
    def __init__(s, P, seed, H=(3, 7, 14, 28), modes=((0, .75), (1, .25)), kk=(0,), neu=("vo", "be", "sz"), skip=(), end=(), D=None, long=False, gate=0):
        s.g, s.P, s.H, s.modes, s.kk = np.random.default_rng(seed), P, H, modes, kk; s.t = [i for i, n in enumerate(P.names) if n not in skip and n[0] != 'K']; s.neu = [P.names.index(k) for k in neu]; s.end = list(end); s.D = D or s.D; s.long = long; s.gate = gate; s.seed = seed      # seeds above 20 were drawn after the gate existed, which uses one more random number
    def ch(s, a, p=None): return a[int(s.g.choice(len(a), p=p))]
    def term(s): return s.ch(s.t)
    def leaf(s, own=False):
        k, d = s.term(), s.ch(s.D); lv = s.P.names[k] in s.LEVEL; T = (0, k, 0); u = s.g.random()
        if u < .22:
            q = s.term(); v = [T] if s.P.names[k] != "lc" else [T, (O["DELTA"], 1, 0)]
            return v + [(0, q, 0), (O[s.ch(("CORR", "BETA"), (.75, .25))], max(d, 7), 0)]
        if u < .30: return [T, (O["MEAN"], s.ch((3, 7, 14)), 0), (O[s.ch(("DELTA", "ZS", "TSR"))], max(d, 7), 0)]
        ops = (("DELTA", "ZS", "TSR", "MAXR", "MINR", "AMAX", "AMIN", "STD", "EWM"), (.24, .16, .14, .1, .1, .06, .06, .06, .08)) if lv else (("MEAN", "EWM", "ZS", "TSR", "STD", "SKEW", "DELTA", "MAXR", "MINR"), (.32, .16, .12, .1, .1, .07, .05, .04, .04))
        if own and not lv: ops = (("ZS", "TSR", "MEAN", "EWM"), (.3, .3, .2, .2))
        op = s.ch(*ops); return [T, (O[op], min(d, 120) if op in ("TSR", "MAXR", "MINR", "AMAX", "AMIN") else d, 0)]
    def expr(s, own=False):
        rk = [] if own and s.g.random() < .7 else [(O["RANK"], 0, 0)]; e = s.leaf(own) + rk; n = s.ch((1, 2, 3), (.3, .5, .2))
        for _ in range(n - 1): e = e + s.leaf(own) + ([(O["TSR"], 60, 0)] if not rk else rk) + [(O[s.ch(("ADD", "SUB", "MUL", "GATE"), (.3, .3, .2, .2))], 0, 0)]
        return e
    def one(s):
        m = s.ch([a for a, _ in s.modes], [b for _, b in s.modes]); own = m == 1; e = s.expr(own); u = s.g.random()
        if not own and s.g.random() < .25: e = e + [(O["NEU"], s.ch(s.neu), 0)]
        S = len(s.P.states)
        if u < .1: e = e + [(O["SOFF"], int(s.g.integers(S)), int(s.g.integers(2)))]
        elif u < .16: e = e + [(O["SFLIP"], int(s.g.integers(S)), 0)]
        elif u < .24: e = e + s.expr(own) + [(O["SPICK"], int(s.g.integers(S)), 0)]
        if s.long and s.g.random() < .5: e = e + [(O['NEG'], 0, 0)]      # a long-only book cannot use a formula upside down, so the grammar makes both
        if (s.gate or s.seed > 20) and s.g.random() < s.gate:                                                  # cash unless the stock's own condition is on
            k = s.P.names.index(s.ch(("lc", "lh", "ll"))) if s.g.random() < .5 else s.term(); lv = s.P.names[k] in s.LEVEL; e = e + s.end + [(0, k, 0)] + ([] if lv else [(O["MEAN"], s.ch((3, 10)), 0)]) + [(O[s.ch(("DELTA", "ZS", "TSR"), (.5, .25, .25))], s.ch(s.D), 0), (O["GATE"], 0, 0)]; return (e, m, s.ch(s.kk), s.ch(s.H))
        return (e + s.end, m, s.ch(s.kk), s.ch(s.H))
    def many(s, n):
        out, seen = [], set()
        while len(out) < n:
            f = s.one(); k = str(f)
            if k not in seen: seen.add(k); out.append(f)
        return out


def stat(x, ann=365):
    x = x.dropna(); e = (1 + x).cumprod(); sd = x.std(); return dict(sr=x.mean() / sd * ann**.5 if sd > 0 else 0, cagr=(e.iloc[-1] ** (ann / len(x)) - 1) * 100, dd=-(e / e.cummax().clip(lower=1) - 1).min() * 100, vol=sd * ann**.5 * 100)
years = lambda x: " ".join(f"{t.year % 100}:{v * 100:+.0f}" for t, v in ((1 + x).resample("YE").prod() - 1).items())  # noqa: E731
def log(kind, nm, x, start="2022-01-01", ann=365, show=True):
    x = x[start:]; s = stat(x, ann)
    if show: print(f"{nm:46} sr{s['sr']:5.2f} cagr{s['cagr']:6.1f} dd{s['dd']:5.1f} vol{s['vol']:5.1f} | {years(x)}", flush=True)
    with open(ME / "trials.csv", "a", newline="") as f: csv.writer(f).writerow([kind, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), years(x)])
    return s

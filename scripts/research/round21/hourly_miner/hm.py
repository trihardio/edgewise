"""Python side of hm.c (round 20's am.c, own-history scale 720 bars instead of 120): one-year hourly chunks, grammar with hour windows, scoring to daily sums."""
import csv, ctypes, json, os, pickle, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, pandas as pd  # noqa: E402
ME = Path(__file__).resolve().parent; D = ME / "data"; SO = D / "hm.so"
if not SO.exists() or SO.stat().st_mtime < (ME / "hm.c").stat().st_mtime: t_ = f"{SO}.{os.getpid()}"; subprocess.run(["cc", "-O3", "-mcpu=native", "-shared", "-fPIC", "-o", t_, str(ME / "hm.c"), "-lm"], check=True); os.replace(t_, SO)
LIB = ctypes.CDLL(str(SO)); VP, L = ctypes.c_void_p, ctypes.c_long
OPS = "TERM MEAN STD DELTA ZS TSR EWM AMAX AMIN DELAY SKEW CORR BETA ADD SUB MUL GATE RANK NEU SOFF SFLIP SPICK ABS NEG MAXR MINR NEUK".split(); O = {k: i for i, k in enumerate(OPS)}
class CP(ctypes.Structure): _fields_ = [("T", L), ("N", L), ("K", L), ("X", VP), ("net", VP), ("state", VP), ("side", VP), ("vol", VP), ("znet", VP), ("off", VP), ("ui", VP), ("perm", VP), ("R", L), ("buy", VP), ("sell", VP), ("bench", VP)]
ptr = lambda a: a.ctypes.data_as(VP)  # noqa: E731
YEARS = range(2020, 2027); DEC0 = pd.Timestamp("2026-12-01")


class Chunk:
    """null=seed: every coin earns, for 13 weeks at a time, the return of another member in units of its own swing."""
    def __init__(s, Y, top=100, null=0, dec=False):
        d = s.D = D / f"c{Y}"; m = json.load(open(d / "meta.json")); s.Y, s.names, s.cols, s.states = Y, m["names"], m["cols"], m["states"]; s.idx = pd.DatetimeIndex(np.load(d / "idx.npy")); s.X = np.load(d / "X.npy", mmap_mode="r"); s.K, s.N, s.T = s.X.shape
        s.net, s.ret, s.state, s.side = (np.load(d / f"{k}.npy") for k in ("net", "ret", "state", "side")); u = np.load(d / "uni.npy").astype(bool)
        if top < 100: u &= np.load(d / "rank.npy") <= top
        s.vol = np.clip(np.nan_to_num(np.array(s.X[s.names.index("vo")]), nan=.02), .002, None); s.u = u
        if null:
            g = np.random.default_rng(null); z = np.clip(s.net[:, 1:] / s.vol[:, :-1], -25, 25); q = np.zeros_like(s.net); Bk = 91 * 24
            for a in range(0, s.T - 1, Bk):
                mem = np.nonzero(u[:, a:a + Bk].any(1))[0]; q[mem, a + 1:a + Bk + 1] = z[g.permutation(mem), a:a + Bk] * s.vol[mem, a:a + Bk][:, :z[:, a:a + Bk].shape[1]]
            s.net = q
        s.w0 = int(s.idx.searchsorted(pd.Timestamp(f"{Y}-01-01"))) if Y > 2020 else int(s.idx.searchsorted(pd.Timestamp("2020-07-01"))); s.end = s.T if dec or Y < 2026 else int(s.idx.searchsorted(DEC0))
        s.off = np.r_[0, np.cumsum(u.sum(0))].astype(np.int32); s.ui = np.nonzero(u.T)[1].astype(np.int32)
        s.c = CP(s.T, s.N, s.K, ptr(s.X), ptr(s.net), ptr(s.state), ptr(s.side), ptr(s.vol), None, ptr(s.off), ptr(s.ui), None, 0, None, None, None)
        s.days = s.idx[s.w0:s.end:24].normalize()

    def day(s, x): return x[..., s.w0:s.end].reshape(*x.shape[:-1], -1, 24).sum(-1)
    def score(s, F, thr=4):
        """Daily gross and cost of every formula, [formulas][days of this year]."""
        n = len(s.days); G, C = np.zeros((len(F), n), np.float32), np.zeros((len(F), n), np.float32)
        def one(i):
            p, mode, kk, H = F[i]; g = np.array(p, np.int32).ravel(); a, b = np.zeros(s.T, np.float32), np.zeros(s.T, np.float32); LIB.score(ctypes.byref(s.c), ptr(g), len(p), mode, kk, H, ptr(a), ptr(b), None); G[i], C[i] = s.day(a), s.day(b)
        with ThreadPoolExecutor(thr) as ex: list(ex.map(one, range(len(F))))
        return G, C
    def books(s, F, coef, thr=3):
        """coef [books][formulas] -> [books][T][N]"""
        coef = np.asarray(coef, np.float32); B = len(coef); use = np.nonzero(coef.any(0))[0]; parts = [p for p in np.array_split(use, thr) if len(p)]; A = [np.zeros((B, s.T, s.N), np.float32) for _ in parts]
        def one(a, ix):
            for i in ix:
                p, mode, kk, H = F[i]; g = np.array(p, np.int32).ravel(); c = np.ascontiguousarray(np.repeat(coef[:, i:i + 1], s.T, 1)); LIB.addmany(ctypes.byref(s.c), ptr(g), len(p), mode, kk, H, L(B), ptr(c), ptr(a))
        with ThreadPoolExecutor(thr) as ex: list(ex.map(one, A, parts))
        for a in A[1:]: A[0] += a
        return A[0]


class Meta:
    def __init__(s): m = json.load(open(D / "c2024/meta.json")); s.names, s.states = m["names"], m["states"]
class Grammar:
    """Round 20's grammar with windows in hours. H: hours a signal is spread over (the hold)."""
    D = (4, 8, 24, 72, 168, 336); SM = (4, 8, 24); LEVEL = {"lc", "lh", "ll", "lqv", "sz", "ag", "vo", "be", "sq", "ts"}
    def __init__(s, seed, H=(8, 16, 24, 48, 72), modes=((0, .7), (3, .3)), skip=(), neutral=False):
        P = Meta(); s.g, s.H, s.modes, s.names, s.S = np.random.default_rng(seed), H, modes, P.names, len(P.states); s.t = [i for i, n in enumerate(P.names) if n not in skip and n[0] != "K"]; s.neu = [P.names.index(k) for k in ("vo", "be", "sz")]; s.end = [(O["NEUK"], len(P.names) - 3, 3)] if neutral else []
    def ch(s, a, p=None): return a[int(s.g.choice(len(a), p=p))]
    def leaf(s):
        k, d = s.ch(s.t), s.ch(s.D); lv = s.names[k] in s.LEVEL; T = (0, k, 0); u = s.g.random()
        if u < .18: q = s.ch(s.t); return ([T] if s.names[k] != "lc" else [T, (O["DELTA"], 1, 0)]) + [(0, q, 0), (O[s.ch(("CORR", "BETA"), (.75, .25))], max(d, 24), 0)]
        if u < .30: return [T, (O["MEAN"], s.ch(s.SM), 0), (O[s.ch(("DELTA", "ZS", "TSR"))], max(d, 24), 0)]
        ops = (("DELTA", "ZS", "TSR", "MAXR", "MINR", "AMAX", "AMIN", "STD", "EWM"), (.24, .16, .14, .1, .1, .06, .06, .06, .08)) if lv else (("MEAN", "EWM", "ZS", "TSR", "STD", "SKEW", "DELTA", "MAXR", "MINR"), (.34, .18, .12, .08, .08, .06, .06, .04, .04))
        op = s.ch(*ops); return [T, (O[op], min(d, 168) if op in ("TSR", "MAXR", "MINR", "AMAX", "AMIN") else d, 0)]
    def expr(s):
        e = s.leaf() + [(O["RANK"], 0, 0)]
        for _ in range(s.ch((0, 1, 2), (.3, .5, .2))): e = e + s.leaf() + [(O["RANK"], 0, 0), (O[s.ch(("ADD", "SUB", "MUL", "GATE"), (.3, .3, .2, .2))], 0, 0)]
        return e
    def one(s):
        m = s.ch([a for a, _ in s.modes], [b for _, b in s.modes]); e = s.expr(); u = s.g.random()
        if s.g.random() < .25: e = e + [(O["NEU"], s.ch(s.neu), 0)]
        if u < .15: e = e + [(O["SOFF"], int(s.g.integers(s.S)), int(s.g.integers(2)))]
        elif u < .22: e = e + [(O["SFLIP"], int(s.g.integers(s.S)), 0)]
        elif u < .30: e = e + s.expr() + [(O["SPICK"], int(s.g.integers(s.S)), 0)]
        return (e + s.end, m, 0, s.ch(s.H))
    def many(s, n):
        out, seen = [], set()
        while len(out) < n:
            f = s.one()
            if str(f) not in seen: seen.add(str(f)); out.append(f)
        return out


def txt(f, P=None):
    P = P or Meta(); p, mode, kk, H = f; st = []
    for op, a, b in p:
        n = OPS[op]
        if n == "TERM": st.append(P.names[a])
        elif n in ("CORR", "BETA"): y, x = st.pop(), st.pop(); st.append(f"{n.lower()}({x},{y},{a})")
        elif n in ("ADD", "SUB", "MUL", "GATE"): y, x = st.pop(), st.pop(); st.append(f"({x} if {y}>0)" if n == "GATE" else f"({x}{dict(ADD='+', SUB='-', MUL='*')[n]}{y})")
        elif n == "SPICK": y, x = st.pop(), st.pop(); st.append(f"({P.states[a]}?{x}:{y})")
        elif n in ("SOFF", "SFLIP"): st.append(f"{n.lower()}({'not ' if b else ''}{P.states[a]},{st.pop()})")
        elif n == "NEU": st.append(f"neu_{P.names[a]}({st.pop()})")
        else: st.append(f"{n.lower()}{a or ''}({st.pop()})")
    return f"{st[0]} | m{mode} H{H}"
def stat(x, ann=365):
    x = x.dropna(); e = (1 + x).cumprod(); sd = x.std(); return dict(sr=x.mean() / sd * ann**.5 if sd > 0 else 0, cagr=(e.iloc[-1] ** (ann / len(x)) - 1) * 100, dd=-(e / e.cummax().clip(lower=1) - 1).min() * 100, vol=sd * ann**.5 * 100)
years = lambda x: " ".join(f"{t.year % 100}:{v * 100:+.0f}" for t, v in ((1 + x).resample("YE").prod() - 1).items())  # noqa: E731
def log(kind, nm, x, show=True):
    s = stat(x)
    if show: print(f"{nm:44} sr{s['sr']:5.2f} cagr{s['cagr']:6.1f} dd{s['dd']:5.1f} vol{s['vol']:5.1f} | {years(x)}", flush=True)
    with open(ME / "trials.csv", "a", newline="") as f: csv.writer(f).writerow([kind, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), years(x)])
    return s

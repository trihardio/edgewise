"""Own rebuild of 'IDX Vote Book Plus' from the claim's text. Panel, Vote Book and traded account: the round 20 reviewer's, written without the lab's code."""
import sys, pathlib, itertools, subprocess, ctypes as C, time
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; R20 = ME.parents[1] / "round20/review_idx_improve"; LAB = ME.parent / "idx_fast_strength"
sys.path.insert(0, str(R20)); sys.dont_write_bytecode = True
import core
from core import load, Sim, order, rates, stat, tick
so = ME / "data/fast.so"
if not so.exists() or so.stat().st_mtime < (ME / "fast.c").stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(ME / "fast.c"), "-lm"], check=True)
FL = C.CDLL(str(so)); FL.set_labq(1); P, d = core.P, C.c_double; DF = pd.DataFrame; R = np.ascontiguousarray
GRID = list(itertools.product(range(6), (.8, .9), range(3), range(3), (1, 5), (5, 10, 15, 20), (2., 2.5, 3.)))   # score, cut, nearness, state, every, K, trail

class Fast:
    def __init__(s, D, kind="fast"):
        s.D, s.days, s.yr = D, D["days"], D["days"].year.to_numpy(); s.S = Sim(D); s.T, s.N = D["C"].shape; s.at = lambda x: s.days.searchsorted(pd.Timestamp(x)); s.a = s.at("2006-06-01"); s.rate = R(np.nan_to_num(rates(s.days))); s.b0 = s.at("2011-01-01")
        Cf = DF(D["Cf"].astype("float64")); pool = D["pool"]; c = Cf.to_numpy(); mom = lambda n: (Cf / Cf.shift(n) - 1); rk = lambda x: DF(np.where(pool, x, np.nan)).rank(axis=1, pct=True).to_numpy("float32")
        hi = Cf.rolling(250, min_periods=200).max().to_numpy(); s50 = Cf.rolling(50, min_periods=50).mean().to_numpy(); vol = (Cf / Cf.shift(1) - 1).rolling(60, min_periods=40).std(); m20 = mom(20)
        if kind == "fast": X = [mom(10), m20, mom(40), m20.rolling(5).mean(), m20 / vol, (rk(m20) + rk(mom(60)) + rk(c / hi)) / 3]
        else: y = mom(252); X = [mom(120), y, mom(180), y.rolling(5).mean(), y / (Cf / Cf.shift(1) - 1).rolling(250, min_periods=200).std(), (rk(y) + rk(mom(120)) + rk(c / hi)) / 3]
        s.rank = [R(rk(np.asarray(x, "float64"))) for x in X]; tk = tick(D["R"]) / D["R"]; up = pool & (c > s50); s.ok = [up & (c >= .95 * hi), up & (c >= .95 * hi) & (tk < .007), up & (c >= .85 * hi)]
        s.cand = [[R(order(r, o & (r >= .8), 60)) for o in s.ok] for r in s.rank]
        br = pd.Series(D["br"]).rolling(5).mean(); s.st = br.rolling(729, min_periods=250).rank(pct=True).to_numpy(); s.state = [R(np.ones(s.T, "uint8")), R((s.st >= .4).astype("uint8")), R((s.st >= .6).astype("uint8"))]
        r20 = Cf / Cf.shift(20) - 1; s.r20all = r20.where(D["tr"]).rank(axis=1, pct=True).to_numpy("float32"); s.upday = D["tr"] & (c > Cf.shift(1).to_numpy())
    def voter(s, v, sized=False, W=None, on=None, cx=1., rate=True, cand=None):
        i, q, o, g, e, K, tl = v; out = np.zeros(s.T); z = np.zeros(s.T)
        FL.fast(C.byref(s.S.m), int(s.a), s.T, P(s.cand[i][o] if cand is None else cand), 60, P(s.rank[i]), d(q), P(s.state[g]), e, K, d(5.), d(tl), d(cx), int(sized), P(s.rate if rate else z), P(out), P(W) if W is not None else None, P(R(on.astype("uint8")) if on is not None else s.S.none)); return out
    def pick(s, X, top=40):
        ex = X - s.rate; o = {}
        for Y in range(2010, 2027): q = ex[:, s.a:s.yr.searchsorted(Y)]; o[Y] = np.argsort(-q.mean(1) / (q.std(1) + 1e-12), kind="stable")[:top]
        return o
    def weights(s, picks, sized=True, cx=1., cand=None):
        W = np.zeros((s.T, s.N))
        for n in sorted(set(np.concatenate(list(picks.values())))): s.voter(GRID[n], sized, W, np.isin(s.yr, [Y for Y in picks if n in picks[Y]]), cx, cand=None if cand is None else cand[GRID[n][0]][GRID[n][2]])
        return W / 40
    def fin(s, W): W = np.where(W < .01, 0, W); return W * np.minimum(1.25, 1 / np.maximum(W.sum(1), .01))[:, None]
    def clock(s, W, mx, need=None):
        """A rise of over 1 point waits for a day the stock closes up, at most mx sessions. Falls pass at once."""
        E = np.zeros_like(W); e = np.zeros(s.N); w = np.zeros(s.N, int); go = s.upday if need is None else s.upday & need
        for t in range(s.a, s.T): x = W[t]; r = x > e + .01; w = np.where(r, w + 1, 0); f = ~r | go[t] | (w > mx); e = np.where(f, x, e); w = np.where(f, 0, w); E[t] = e
        return E
    def plus(s, VB, FW, shares=(0, .15, .25, .35, .5), clocks=(0, 1, 2, 3)):
        o = np.zeros_like(VB); fast = s.r20all > .8
        for f in shares:
            W = (1 - f) * VB + f * FW
            for k in clocks: o += W if k == 0 else s.clock(W, (5, 10, 10)[k - 1], fast if k == 3 else None)
        return o / len(shares) / len(clocks)
    def run(s, W, cmax=1., **k): return s.S.account(s.at("2010-01-01"), W, s.rate, cmax=cmax, **k)
def show(n, r, F):
    z = stat(r, F.days); e = (r - F.rate)[F.b0:]; print(f"{n:34} {z['cagr']:5} Sh {z['sharpe']:4} xb {e.mean() / e.std() * 243 ** .5:4.2f} DD {z['dd']:4} ex1 {z['ex1']:5} ex2 {z['ex2']:5} | {z['years']}", flush=True); return z

"""Use the fast strength only to time trades the Vote Book makes anyway: wait with a buy, wait with a sale."""
from fs import *
r0 = Q(W0)["2011":]; line("Vote Book, repaired", r0, r0); S = roll_rank(pd.Series(BR).rolling(5).mean()); C = m("C"); fin = np.isfinite(C); p20, p5, p10 = (prank(lagk(n), fin) for n in (20, 5, 10)); w0 = np.where(np.asarray(W0) < .004, 0, np.minimum(W0, .1)).astype("float32")
r5, r1 = lagk(5), lagk(1); a = at("2009-12-01")
def timed(buy=None, sell=None, trim=None, bmax=20, smax=40):
    """buy/sell/trim: bool arrays, True = allowed to act today. A buy waits at most bmax sessions, a full sale at most smax."""
    A = np.zeros((T, N), "float32"); cur = w0[a].copy(); wb = np.zeros(N, int); ws = np.zeros(N, int)
    for t in range(a, T):
        g = w0[t]; up, out, dn = g > cur, (g == 0) & (cur > 0), (g < cur) & (g > 0); act = np.ones(N, bool)
        if buy is not None: act &= ~(up & ~buy[t] & (wb < bmax)); wb = np.where(up & ~act, wb + 1, 0)
        if sell is not None: act &= ~(out & ~sell[t] & (ws < smax)); ws = np.where(out & ~act, ws + 1, 0)
        if trim is not None: act &= ~(dn & ~trim[t])
        cur = np.where(act, g, cur); A[t] = cur
    s = A.sum(1); return (A * np.minimum(1, 1 / np.maximum(s, 1e-9))[:, None]).astype("float32")
n = 0; ST = lambda x: (S >= x)[:, None]
B = {"p20>.6": p20 > .6, "p20>.8": p20 > .8, "p20>.8 only in good state": (p20 > .8) | ~ST(.6), "p20<.8 (not yet fast)": p20 < .8, "r5<0": r5 < 0, "r5<5%": r5 < .05, "down day": r1 <= 0, "up day": r1 > 0, "p5<.5": p5 < .5}
for k, v in B.items():
    for bm in (5, 20): line(f"buy waits for {k}, max {bm}", Q(timed(buy=v, bmax=bm))["2011":], r0); n += 1
X = {"p20<.8": p20 < .8, "p20<.6": p20 < .6, "p20<.8 good state": (p20 < .8) | ~ST(.6), "p20<.6 good state": (p20 < .6) | ~ST(.6), "p10<.5": p10 < .5, "up day": r1 > 0, "p5>.5": p5 > .5, "r5>0": r5 > 0}
for k, v in X.items():
    for sm in (5, 40): line(f"sale waits for {k}, max {sm}", Q(timed(sell=v, smax=sm))["2011":], r0); n += 1
for k in ("p20<.8", "p20<.6"): line(f"trims wait for {k}", Q(timed(trim=X[k]))["2011":], r0); line(f"sales, trims wait for {k}", Q(timed(sell=X[k], trim=X[k]))["2011":], r0); n += 2
log("b2", n, "fast strength as the clock for Vote Book buys and sales")

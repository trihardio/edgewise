"""The fast vote book under stress, and the ways to fit it to the Vote Book: idle money only, up-day clock, both."""
from c2 import *; from b4 import timed as _t
r0 = Q(W0)["2011":]; R = table(); pk = pick(R); V = np.load(D / "V_fast.npy"); WF = targets(V); rf = Q(WF)["2011":]; up = np.nan_to_num(lagk(1)) > 0; n = 0
def clock(W, ok=up, bmax=5):
    a = at("2009-12-01"); w0 = np.where(W < .004, 0, np.minimum(W, .1)).astype("float32"); A = np.zeros((T, N), "float32"); cur = w0[a].copy(); wb = np.zeros(N, int)
    for t in range(a, T):
        g = w0[t]; u = g > cur + .01; act = ~(u & ~ok[t] & (wb < bmax)); wb = np.where(u & ~act, wb + 1, 0); cur = np.where(act, g, cur); A[t] = cur
    return (A * np.minimum(1, 1 / np.maximum(A.sum(1), 1e-9))[:, None]).astype("float32")
def cap1(W): return (W * np.minimum(1, 1 / np.maximum(W.sum(1), .01))[:, None]).astype("float32")
inv = np.minimum(W0, .1).sum(1); print("Vote Book money at work by market state fifth", {k: round(float(inv[(np.ceil(S * 5) == k) & (YR >= 2011)].mean()), 2) for k in range(1, 6)}, "fast book", {k: round(float(WF[(np.ceil(S * 5) == k) & (YR >= 2011)].sum(1).mean()), 2) for k in range(1, 6)})
line("fast vote book", rf, r0, True); b = max(years(rf), key=years(rf).get); print("   without", b, st(rf[rf.index.year != b])["cagr"], "without 2021 and 2025", st(rf[~rf.index.year.isin([2021, 2025])])["cagr"], "Vote Book", st(r0[~r0.index.year.isin([2021, 2025])])["cagr"])
for k, a in (("Rp 1 bn", dict(cap=1e9)), ("one session late", dict(lag=1)), ("2x costs", dict(k=2.)), ("no interest", dict(rate=0.)), ("sells 10% of a day, impact .5", dict(sadv=.1, imp=.5))): line("   " + k, Q(WF, **a)["2011":]); n += 1
WC = clock(WF); line("fast, up-day clock", Q(WC)["2011":], rf); n += 1
W0m = np.minimum(W0, .1); room = np.maximum(1 - W0m.sum(1), 0)
for f in (.5, 1.):
    A = f * WF; A = A * np.minimum(1, room / np.maximum(A.sum(1), .01))[:, None]; W = (W0m + A).astype("float32"); line(f"Vote Book + fast x {f} with idle money only", Q(W)["2011":], r0, True); line("   with the up-day clock", Q(clock(W))["2011":], r0); line("   2x costs", Q(W, k=2.)["2011":], Q(W0, k=2.)["2011":]); n += 3
WJ = cap1(.75 * W0m + .25 * WF); line("75/25 with the clock", Q(clock(WJ))["2011":], r0, True); line("Vote Book with the clock", Q(clock(np.asarray(W0m)))["2011":], r0, True); n += 2
z = []
for s in range(12):
    g = np.random.default_rng(s); x = g.normal(size=(T, N)).astype("float32")
    for i in range(1, T): x[i] = .985 * x[i - 1] + .1726 * x[i]
    x = prank(x); v = votes({y: q[:10] for y, q in pk.items()}, key=x); r = Q(targets(v))["2011":]; q = Q(cap1(.75 * W0m + .25 * targets(v)))["2011":]; z.append((cagr(r), (r - bl.reindex(r.index)).mean() / r.std() * 15.59, dd(r), (q - bl.reindex(q.index)).mean() / q.std() * 15.59))
z = np.array(z); v10 = Q(targets(votes({y: q[:10] for y, q in pk.items()})))["2011":]; line("fast, best 10 voters (what the random runs copy)", v10); print("random names from the same lists: a year, Sharpe over bills, fall, joined Sharpe: mean", z.mean(0).round(2), "best", z.max(0).round(2))
log("c3", n + 1, "stress of the fast vote book, idle-money and clock joins, 12 random-name runs")

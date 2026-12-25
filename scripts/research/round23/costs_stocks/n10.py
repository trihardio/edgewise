"""The two other IDX books this engine can run: Neural Rank (ten names) and the 52-week Leaders (ten names). Live form against the average of its neighbours in one account, trading to the edge."""
from vt import *; import ix
t = table(); n3 = t.score[1]; n = 0
def rep(nm, q, q2, b, b2):
    z, z2, G, G2 = ix.stat(q), ix.stat(q2), ix.gap(q, b, 300), ix.gap(q2, b2, 300); print(f"{nm:46s} {z['cagr']:5.1f}% Sh {z['sh']:.2f} DD {z['dd']:4.1f} t/o {q['turn'][ix.i0].mean() * 243:4.1f} cost {100 * (q['fee'] + q['tick'])[ix.i0].mean() * 243:4.1f} inv {q['inv'][ix.i0].mean():.2f} |eq {G['eq']:+5.1f} dSh {G['dsh']:+.2f} t {G['t']:4.1f} {G['better']:2d} |2x {z2['cagr']:5.1f}% DD {z2['dd']:4.1f} eq {G2['eq']:+5.1f} dSh {G2['dsh']:+.2f} t {G2['t']:4.1f} {G2['better']:2d}", flush=True)
R0 = 0 * ix.rate; w = {cx: voter(t, n3, K=10, keep=40, gate=2, cx=cx)[0] for cx in (1, 2)}; one = {cx: [ix.run(voter(t, n3, K=10, keep=40, gate=2, cx=cx, offs=[k])[0], .02, cx=cx, rt=R0, cmax=.2) for k in range(5)] for cx in (1, 2)}
print("Neural Rank, one start day, five of them:", [round(ix.stat(q)["cagr"], 1) for q in one[1]], [round(ix.stat(q)["sh"], 2) for q in one[1]], "| 2x", [round(ix.stat(q)["cagr"], 1) for q in one[2]], "turnover", round(np.mean([q["turn"][ix.i0].mean() * 243 for q in one[1]]), 1), "cost", round(np.mean([100 * (q["fee"] + q["tick"])[ix.i0].mean() * 243 for q in one[1]]), 1)); b, b2 = one[1][0], one[2][0]
rep("Neural Rank, live form (first start day)", b, b2, b, b2); av = {cx: np.mean([voter(t, n3, K=K, keep=4 * K, every=ev, gate=2, cx=cx)[0] for K in (8, 10, 12) for ev in (5, 10)], 0) for cx in (1, 2)}
for nm, W in (("five start days in one account", w), ("mean of 8, 10, 12 names, looks of 5 and 10", av)):
    for bd, e in ((.01, 0.), (.02, 1.), (.03, 1.)): rep(f"  {nm} b{bd} e{e:.0f}", *(ix.run(W[cx], bd, edge=e, cx=cx, rt=R0, cmax=.2) for cx in (1, 2)), b, b2); n += 1
def leaders(v, cx):
    q, g, K, fl, st, tl = v; out, tu, W = np.zeros(t.T), np.zeros(t.T), np.zeros((t.T, t.N)); E.leaders(C.byref(t.m), t.a0, t.T, P(t.cand), t.cand.shape[1], P(t.gate[g]), d_(q), K, fl, d_(st), d_(tl), d_(cx), 0, None, P(out), None, P(np.ones(t.T, "uint8")), P(tu), P(W)); return out[t.i0:], tu[t.i0:], W[t.i0:]
L1 = {cx: leaders((.90, 2, 10, 1, 5., 2.5), cx) for cx in (1, 2)}; q = {cx: dict(ret=L1[cx][0], turn=L1[cx][1], fee=L1[cx][1] * .002 * cx, tick=L1[cx][1] * 0, inv=L1[cx][2].sum(1)) for cx in (1, 2)}; b, b2 = q[1], q[2]; rep("Leaders ten, live form (cost: fees only)", b, b2, b, b2)
LV = {cx: np.array(ix.W("lead", cx)) for cx in (1, 2)}
for bd, e in ((.01, 0.), (.01, 1.), (.02, 1.), (.03, 1.)): rep(f"  mean of the 40 Leaders voters b{bd} e{e:.0f}", *(ix.run(np.where(LV[cx] < .01, 0, LV[cx]), bd, edge=e, cx=cx, rt=R0, cmax=.15) for cx in (1, 2)), b, b2); n += 1
ix.trials("n10", n + 12, "Neural Rank and Leaders: averages, band, edge")

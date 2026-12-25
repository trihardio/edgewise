"""One IDX account for the Vote Book and Neural Three: netting against two accounts refilled each January."""
from ix import *
z = np.zeros(T); PT = .385; K3 = dict(rt=0 * rate, cmax=1 / 3 + 1e-9); n = 0
W3 = np.load(ME / "data/W3_6.npy", mmap_mode="r"); W3b = np.load(ME / "data/W3_12.npy", mmap_mode="r"); live3 = {cx: W("three", cx) for cx in (1, 2)}
def two(a, b, p=PT):           # two accounts, money moved each January only
    A_, B_ = (np.cumprod(1 + np.where(yr >= 2011, x["ret"], 0)) for x in (a, b)); o = np.zeros(T); 
    for Y in YRS:
        i = np.flatnonzero(yr == Y); k = i[0] - 1; e = np.r_[1, (1 - p) * A_[i] / A_[k] + p * B_[i] / B_[k]]; o[i] = e[1:] / e[:-1] - 1
    return dict(ret=o) | {k: (1 - p) * a[k] + p * b[k] for k in ("turn", "fee", "tick", "inv")}
old = {cx: two(run(W("vote", cx), .01, cx=cx), run(live3[cx], .02, cx=cx, **K3)) for cx in (1, 2)}
def rep(nm, q, q2, yrs=False):
    s, s2, G, G2 = stat(q), stat(q2), gap(q, old[1], 400), gap(q2, old[2], 400); print(f"{nm:52s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} DD {s['dd']:4.1f} ex1 {s['ex1']:4.1f} t/o {q['turn'][i0].mean() * 243:4.1f} cost {100 * (q['fee'] + q['tick'])[i0].mean() * 243:4.1f} inv {q['inv'][i0].mean():.2f} |eq {G['eq']:+5.1f} dSh {G['dsh']:+.2f} t {G['t']:4.1f} {G['better']:2d} |2x {s2['cagr']:5.1f}% DD {s2['dd']:4.1f} eq {G2['eq']:+5.1f} dSh {G2['dsh']:+.2f} t {G2['t']:4.1f} {G2['better']:2d}", flush=True)
    if yrs: print("     ", " ".join(f"{100 * v:.0f}" for v in s["y"].values()))
rep("two accounts, live forms", old[1], old[2], True)
new = {cx: two(run(W("vote", cx), .025, cx=cx, edge=1), run(W3[cx - 1], .04, cx=cx, edge=1, **K3)) for cx in (1, 2)}; rep("two accounts, new forms", new[1], new[2], True)
for nm, w3 in (("live Three", live3), ("mean of 6", {1: W3[0], 2: W3[1]}), ("mean of 12", {1: W3b[0], 2: W3b[1]})):
    for cm in (.2,):
        w = {cx: (1 - PT) * W("vote", cx) + PT * np.array(w3[cx], "float64") for cx in (1, 2)}
        for b, e in ((.01, 0.), (.01, 1.), (.015, 1.), (.02, 1.), (.025, 1.), (.03, 1.)): q = {cx: run(w[cx], b, cx=cx, edge=e, cmax=cm) for cx in (1, 2)}; rep(f"one account, {nm}, b{b} e{e:.0f}", q[1], q[2], b == .02); n += 1
trials("one", n, "Vote Book and Neural Three netted in one account")

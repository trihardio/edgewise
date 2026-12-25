"""Neural Three, rolling: (a) one version picked each January, (b) the targets of many versions averaged in one account. usage: n3b.py <table> <nets>"""
from vt import *; import ix, sys, itertools
tab, nets = (sys.argv[1:] + ["new", "new_refit"])[:2] if len(sys.argv) > 2 else ("new", "new_refit"); t = table(tab, nets.split(",")); n3 = t.score[1]; K0 = dict(rt=0 * ix.rate, cmax=1 / 3 + 1e-9); n = 0; tag = f"{tab}_{nets.replace(',', '+')}"
if tab != "new": sys.exit("ix arrays are of the repaired table only")
VS = [(K, K * m, ev) for K in (3, 4, 5) for m in (4, 7, 10) for ev in (5, 10)]; WS = {cx: {v: voter(t, n3, K=v[0], keep=v[1], every=v[2], cx=cx)[0].astype("float32") for v in VS} for cx in (1, 2)}
base = {cx: ix.run(WS[cx][3, 12, 5], .02, cx=cx, **K0) for cx in (1, 2)}; out = {}
def rep(nm, r, r2, yrs=False):
    z, z2, G, G2 = ix.stat(r), ix.stat(r2), ix.gap(r, base[1], 400), ix.gap(r2, base[2], 400); c = lambda q: f"t/o {q['turn'][ix.i0].mean() * 243:4.1f} cost {100 * (q['fee'] + q['tick'])[ix.i0].mean() * 243:4.1f}" if isinstance(q, dict) else ""
    print(f"{nm:38s} {z['cagr']:5.1f}% Sh {z['sh']:.2f} DD {z['dd']:4.1f} ex1 {z['ex1']:4.1f} {c(r)} |eq {G['eq']:+5.1f} dSh {G['dsh']:+.2f} t {G['t']:4.1f} {G['better']:2d} |2x {z2['cagr']:5.1f}% DD {z2['dd']:4.1f} eq {G2['eq']:+5.1f} dSh {G2['dsh']:+.2f} t {G2['t']:4.1f} {G2['better']:2d}", flush=True)
    if yrs: print("     ", " ".join(f"{100 * v:.0f}" for v in z["y"].values()), flush=True)
rep("live form", base[1], base[2], True); val = lambda q: q["ret"]
for b, e in ((.02, 0.), (.04, 1.)):
    R = {cx: np.stack([val(ix.run(WS[cx][v], b, edge=e, cx=cx, **K0)) for v in VS]) for cx in (1, 2)}; n += len(VS)
    p = {}
    for cx in (1, 2): pk, ch = ix.rolling(R[cx]); r = R[cx][pk, np.arange(ix.T)]; r[ix.yr < 2013] = val(base[cx])[ix.yr < 2013]; p[cx] = r; print("   picks", cx, [VS[ch[Y]] for Y in (2013, 2016, 2019, 2022, 2025, 2026)])
    rep(f"picked each January, b{b} e{e:.0f}", p[1], p[2], True)
for nm, S in (("all 18", VS), ("keep 4K-7K (12)", [v for v in VS if v[1] <= 7 * v[0]]), ("every 5 & 10, K3-5, keep 4K", [v for v in VS if v[1] == 4 * v[0]])):
    w = {cx: np.mean([WS[cx][v] for v in S], 0).astype("float64") for cx in (1, 2)}
    for b, e in ((.01, 0.), (.02, 0.), (.02, 1.), (.03, 1.), (.04, 1.)): q = {cx: ix.run(w[cx], b, edge=e, cx=cx, **K0) for cx in (1, 2)}; rep(f"mean of {nm} b{b} e{e:.0f}", q[1], q[2], b == .02 and e == 1); n += 1
    np.save(ME / f"data/W3_{len(S)}.npy", np.stack([w[1], w[2]]).astype("float32"))
ix.trials("n3b", n, "Neural Three rolling pick and averages")

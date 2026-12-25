"""Vote Book: band x edge x size of the targets x tick scaling. Gains at equal swings against the live 1% band."""
from ix import *
base = {cx: run(W("vote", cx), .01, cx=cx) for cx in (1, 2)}; cost = .004 + 2 * CPX; rel = np.clip(cost / .014, .3, 4); n = 0; S = {}
for sc in (1., 1.15, 1.3):
    ws = {cx: (lambda w: w / np.maximum(w.sum(1), 1)[:, None])(W("vote", cx) * sc) for cx in (1, 2)}
    for p in (0, 1.):
        for x in (.01, .015, .02, .025, .03, .035, .04):
            for e in (0., 1.):
                if sc > 1 and p: continue
                q, q2 = (run(ws[cx], np.minimum(x * rel ** p, .099), cx=cx, edge=e, cmax=.10 * sc) for cx in (1, 2)); z, z2, G, G2 = stat(q), stat(q2), gap(q, base[1], 200), gap(q2, base[2], 200); n += 1; S[sc, p, x, e] = q["ret"]
                print(f"x{sc} p{p:.0f} band {x:.3f} edge {e:.0f}: {z['cagr']:5.1f}% Sh {z['sh']:.2f} DD {z['dd']:4.1f} t/o {q['turn'][i0].mean() * 243:4.1f} cost {100 * (q['fee'] + q['tick'])[i0].mean() * 243:4.1f} inv {q['inv'][i0].mean():.2f} | eq {G['eq']:+.1f} dSh {G['dsh']:+.2f} t {G['t']:4.1f} {G['better']:2d} | 2x {z2['cagr']:5.1f}% eq {G2['eq']:+.1f} dSh {G2['dsh']:+.2f} t {G2['t']:4.1f} {G2['better']:2d}", flush=True)
trials("t2", n, "vote: band, edge, target size, tick scaling")

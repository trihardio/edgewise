"""Neural Three: keep rank, calendar, pool by tick width, account band and edge. One account holds all calendars."""
from vt import *; import ix
t = table(); n3 = t.score[1]; rows = 0; K0 = dict(rt=0 * ix.rate, cmax=1 / 3 + 1e-9); base = {}
for cx in (1, 2):
    w, _ = voter(t, n3, cx=cx); base[cx] = ix.run(w, .02, cx=cx, **K0); ix.show(f"live form {cx}x", base[cx])
def go(nm, w, w2, forms=((.02, 0.), (.04, 1.))):
    global rows
    for b, e in forms:
        q, q2 = ix.run(w, b, edge=e, **K0), ix.run(w2, b, edge=e, cx=2., **K0); z, z2, G, G2 = ix.stat(q), ix.stat(q2), ix.gap(q, base[1], 200), ix.gap(q2, base[2], 200); rows += 1
        print(f"{nm:30s} b{b} e{e:.0f} {z['cagr']:5.1f}% Sh {z['sh']:.2f} DD {z['dd']:4.1f} ex1 {z['ex1']:4.1f} t/o {q['turn'][ix.i0].mean() * 243:4.1f} cost {100 * (q['fee'] + q['tick'])[ix.i0].mean() * 243:4.1f} |dSh {G['dsh']:+.2f} t {G['t']:4.1f} {G['better']:2d} |2x {z2['cagr']:5.1f}% dSh {G2['dsh']:+.2f} t {G2['t']:4.1f} {G2['better']:2d}", flush=True)
for K in (3, 4, 5):
    for keep in (4 * K, 7 * K, 10 * K, 15 * K):
        for ev in (5, 10, 20):
            if K > 3 and ev == 20: continue
            go(f"K{K} keep{keep} every{ev}", *(voter(t, n3, K=K, keep=keep, every=ev, cx=cx)[0] for cx in (1, 2)), forms=((.04, 1.),))
for c in (.006, .008, .010): go(f"buy only tick<{c}", *(voter(t, n3, pool=t.cpx <= c, cx=cx)[0] for cx in (1, 2)))
r = n3; 
for lam in (5, 10, 20): s = np.where(t.pool, n3 - lam * t.cpx, np.nan); go(f"score - {lam} x tick", *(voter(t, s, cx=cx)[0] for cx in (1, 2)))
ix.trials("n3", rows, "Neural Three: slots, keep rank, calendar, tick pool, tick penalty")

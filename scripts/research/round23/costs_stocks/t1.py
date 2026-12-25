"""First sweep: changes to the orders of Vote Book sooner (1% band) and Neural Three on five weekdays (2% band), 1x and 2x costs."""
from ix import *
import sys, time
which = sys.argv[1]; K = dict(vote=dict(band=.01), three=dict(band=.02, rt=0 * rate, cmax=1 / 3 + 1e-9))[which]
def roll(w, k): return np.maximum.reduce([np.vstack([w[:1].repeat(i, 0), w[:-i]]) if i else w for i in range(k)])
def ema(w, k): o = w.copy(); a = 2 / (k + 1); [o.__setitem__(t, a * w[t] + (1 - a) * o[t - 1]) for t in range(1, T)]; return np.where(o < .003, 0, o)
def keep(ok_in, w):        # a name may enter only when ok_in; once in, it stays allowed while wanted
    o = np.zeros_like(w); al = np.zeros(N, bool)
    for t in range(T): al = (w[t] > 0) & (al | ok_in[t]); o[t] = w[t] * al
    return o
def cap1(w): return w / np.maximum(w.sum(1), 1)[:, None]
cost = .004 + 2 * CPX; rel = np.clip(cost / .014, .3, 4)
def forms(w0):
    b = K["band"]
    for x in (.01, .015, .02, .025, .03, .04, .05, .06, .08): yield f"band {x}", w0, dict(band=x)
    for p in (.5, 1.): 
        for x in (.015, .02, .03, .04): yield f"band {x} x cost^{p}", w0, dict(band=np.minimum(x * rel ** p, .099))
    for x in (.02, .03, .05): yield f"to the edge, band {x}", w0, dict(band=x, edge=1.); yield f"half way, band {x}", w0, dict(band=x, edge=.5)
    for k in (3, 5, 10): yield f"ema {k}, band .02", ema(w0, k), dict(band=.02)
    for k in (3, 5, 10, 20): yield f"sell after {k} days unwanted, band .02", cap1(roll(w0, k)), dict(band=.02)
    for c in (.006, .008, .010, .0125): yield f"no entry when tick > {c}", keep(CPX <= c, w0), dict(); yield f"no entry when tick > {c}, band .03", keep(CPX <= c, w0), dict(band=.03)
base = {cx: run(W(which, cx), cx=cx, **K) for cx in (1, 2)}; [show(f"base {cx}x", base[cx]) for cx in base]; n = 0
W1, W2 = W(which, 1), W(which, 2)
for (nm, w, k), (_, w2, _) in zip(forms(W1), forms(W2)):
    q = run(w, **(K | k)); q2 = run(w2, cx=2., **(K | k)); z, z2 = stat(q), stat(q2); G, G2 = gap(q, base[1], n=200), gap(q2, base[2], n=200); n += 1
    print(f"{nm:42s} {z['cagr']:5.1f}% Sh {z['sh']:.2f} DD {z['dd']:4.1f} t/o {q['turn'][i0].mean() * 243:4.1f} cost {100 * (q['fee'] + q['tick'])[i0].mean() * 243:4.1f} | dSh {G['dsh']:+.2f} t {G['t']:4.1f} {G['better']:2d}/16 | 2x {z2['cagr']:5.1f}% dSh {G2['dsh']:+.2f} t {G2['t']:4.1f} {G2['better']:2d}/16", flush=True)
trials("t1 " + which, n, "order rules at 1x and 2x")

"""The two IDX changes on the other set of nets (IXD=ix2), fixed form: band 3%, trade to its edge; Three = mean of six versions."""
from vt import *; import ix
t = table("new", (sys.argv[1],)); K3 = dict(rt=0 * ix.rate, cmax=1 / 3 + 1e-9); n3 = t.score[1]
for cx in (1, 2):
    o, q = ix.run(ix.W("vote", cx), .01, cx=cx), ix.run(ix.W("vote", cx), .03, edge=1, cx=cx); ix.show(f"{cx}x vote live", o); ix.show(f"{cx}x vote 3% edge", q); print("    ", ix.fg(ix.gap(q, o)))
    w = np.mean([voter(t, n3, K=K, keep=4 * K, every=ev, cx=cx)[0] for K in (3, 4, 5) for ev in (5, 10)], 0); o, q = ix.run(ix.W("three", cx), .02, cx=cx, **K3), ix.run(w, .03, edge=1, cx=cx, **K3); ix.show(f"{cx}x three live", o); ix.show(f"{cx}x three averaged", q); print("    ", ix.fg(ix.gap(q, o)))

"""One bag = one independent search of 3,000 random formulas. bag.py kind tag lo: picks each January (40, 100 and 300 spread-out formulas), saves the summed weights. December 2026 is computed but not shown."""
import sys; kind, tag_, lo = sys.argv[1:4]; sys.argv = [sys.argv[0], tag_]; lo = int(lo)
from s5 import *
F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(R=10, seed=99, end="2026-12-22"); f0 = P.idx.searchsorted(pd.Timestamp("2026-12-01"))
def cut(g): g = g.copy(); g[:lo] = 0; g[lo + 3000:] = 0; return g
W3 = P.books(F, np.stack([coefw(P, cut(G), C, w) for w in ("div40 .2", "div100 .2", "div300 .2")])); M = 0
for w, W in zip((40, 100, 300), W3): W = W / np.abs(W[:f0]).sum(1)[np.abs(W[:f0]).sum(1) > 0].mean(); M = M + W / 3; x, _ = P.pnl(slow(W, 5)); log(f"bag {kind}", f"{kind} {tag} {lo} div{w}", x[:"2026-11-30"])
x, tu = P.pnl(slow(M, 5)); log(f"bag {kind}", f"{kind} {tag} {lo} mean of three", x[:"2026-11-30"]); np.save(ME / f"data/bag_{kind}_{tag}_{lo}.npy", M.astype(np.float32))

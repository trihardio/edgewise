"""Does a bigger search help? The same picks from the first 1,500, 3,000, 6,000 and 12,000 formulas."""
from s5 import *
F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(seed=99); q = [(m, w) for m in (1500, 3000, 6000, 12000) for w in ("div40 .2", "div100 .2", "div300 .2")]
def cut(m, w): g = G.copy(); g[m:] = 0; return coefw(P, g, C, w)
res = {}
for i in range(0, len(q), 4):
    for (m, w), W in zip(q[i:i + 4], P.books(F, np.stack([cut(m, w) for m, w in q[i:i + 4]]))): x, tu = P.pnl(slow(scale(W, 0), 5)); log("s6 " + tag, f"first {m} {w}", x); res[f"{m} {w}"] = x

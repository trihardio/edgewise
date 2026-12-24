"""First look: the plain calm minus wild book on Binance perps with real holding, fees and funding."""
from lib import *

P = perps()
Z = np.zeros_like(P.c)
B = Z.copy(); B[:, P.btc] = 1
print(P.c.shape, P.idx[-1])
a = P.lr[:, P.btc]
line("BTC", pd.Series(P.ret[:, P.btc], P.idx))
for top in (100, 200, 999):
    U = P.uni(top)
    for s in ("vol30", "vol90", "vol180", "abs90", "idi90", "max30", "bet90"):
        L, K = legs(P, P.sig(s), U)
        g = run(P, .5 * L - .5 * K, k=0); x, tu, by = run(P, .5 * L - .5 * K, parts=True)
        line(f"{s} top{top} gross", g, "s1")
        line(f"{s} top{top} net turn {tu.mean()*365:.0f}", x, "s1")

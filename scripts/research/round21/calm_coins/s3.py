"""What makes the short side survivable? Every variant on the same calm/wild legs, 2020-07 to 2026-12-22."""
from lib import *

P = perps()
Z = np.zeros_like(P.c)
B = Z.copy(); B[:, P.btc] = 1
f7 = P.roll(P.fp, 7, "sum", 5)
for top in (100, 200):
    U = P.uni(top)
    M = np.vstack([Z[:1], norm(U.astype(float))[:-1]])
    line(f"top{top} market itself long", run(P, M), "s3")
    for s in ("vol30", "vol90", "vol180"):
        S = P.sig(s)
        L, K = legs(P, S, U)
        _, KF = legs(P, S, U & (f7 > -.002))
        _, K1 = legs(P, S, U, .4)
        for nm, W, kw in (("plain", L - K, {}), ("stop25", L - K, dict(stop=.25)), ("stop50", L - K, dict(stop=.5)), ("stop100", L - K, dict(stop=1.)),
                          ("trim1.5", L - K, dict(trim=1.5)), ("weekly resize", L - K, dict(H=7, K=1)), ("skip funding", L - KF, {}), ("skip funding stop50", L - KF, dict(stop=.5)),
                          ("many shorts stop50", L - K1, dict(stop=.5)), ("short BTC", L - B, {}), ("short market", L - M, {}), ("BTC against wild", B - K, {}), ("BTC against wild stop50", B - K, dict(stop=.5)),
                          ("market against wild stop50", M - K, dict(stop=.5))):
            line(f"{s} top{top} {nm}", run(P, .5 * W, **kw), "s3")

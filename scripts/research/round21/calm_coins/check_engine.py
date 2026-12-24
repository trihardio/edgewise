"""Second engine for held positions, no stop: each 28-day hold worked out from entry and exit prices, against run(). Also: is the return spread over the four start days?"""
from lib import *

P = perps()
b = pd.Series(P.c[:, P.btc])
on = np.r_[0, (b > b.rolling(200, min_periods=100).mean()).to_numpy()[:-1].astype(float)]
L, K = legs(P, P.sig("vol180"), P.uni(100))
W = .5 * on[:, None] * (L - K)
for j in range(4):
    x = run(P, W, start=j * 7, K=1)
    eq, last, rows = 1.0, np.zeros(W.shape[1]), np.arange(j * 7, len(W), 28)
    for t in rows:
        e = min(t + 28, len(W))
        eq *= 1 - (np.abs(np.where(np.isnan(P.o[t]), 0, W[t]) - last) * P.side).sum()
        w, g = np.where(np.isnan(P.o[t]), 0, W[t]), 0.0
        last = np.zeros(len(w))
        for i in np.flatnonzero(w):
            o, c = P.o[t:e, i], P.c[t:e, i]
            alive = np.flatnonzero(~np.isnan(o))[-1]
            end = P.o[e, i] if e < len(W) and not np.isnan(P.o[e, i]) else c[alive]
            g += w[i] * (end / o[0] - 1) - w[i] * np.nansum(P.fp[t:e, i] * o / o[0])
            if e < len(W) and not np.isnan(P.o[e, i]):
                last[i] = w[i] * end / o[0]
            else:
                g -= abs(w[i]) * end / o[0] * P.side[i]
        eq *= 1 + g
        last = last / (1 + g)
    print("start day", j * 7, "run()", round((1 + x).prod(), 3), "from entry and exit prices", round(eq, 3), "|", years(x[x.index >= "2022"]))

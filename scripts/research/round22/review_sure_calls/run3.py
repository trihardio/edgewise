"""Luck: shift all five signals together against the prices (same clustering, wrong dates) and rerun the whole yearly choice."""
from run2 import *
n = len(x); sg = signals(x); rng = np.random.default_rng(22); SH = rng.integers(252, n - 252, 200); H = np.tile([h for _, h, _ in keys], 10); C = np.tile([c for *_, c in keys], 10); res = []
base = np.array([sg[s].fillna(False).values for s, h, c in keys]).T
for i in range(0, 200, 10):
    R, W = many(x, np.hstack([np.roll(base, s, 0) for s in SH[i:i + 10]]), H, C)
    for j in range(10):
        r, p = chain(x, R[:, 75 * j:75 * j + 75]); r = r[:END]; res.append((stats(r, x)["sh"], stats(r, x)["over"], stats(r["2012":], x)["sh"], stats(r, x)["dd"]))
q = np.array(res); r = full(x)[0]; b = (stats(r, x)["sh"], stats(r, x)["over"], stats(r["2012":], x)["sh"], stats(r, x)["dd"])
for k, nm in enumerate(("sharpe", "over bills", "sharpe 2012+", "dd")): print(nm, "real", b[k], "random median", round(np.median(q[:, k]), 2), "90%", round(np.quantile(q[:, k], .9), 2), "beaten by random", round((q[:, k] >= b[k]).mean(), 3))

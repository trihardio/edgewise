"""Random coins in place of the strongest: same versions, gates, slot counts and slot sizes; each coin keeps a random score for a month."""
from rot import *
import rot
R = np.load(H / "data/grid.npz")["R"]; a0 = ybounds(2020)[0]; a22 = ybounds(2022)[0] - a0; P = chain(R)[3]; rng = np.random.default_rng(11)
mon = (dates.year * 12 + dates.month).to_numpy(); mon = mon - mon.min(); W = np.empty((T, N)); out = []; ver = {}
def book(rnd):
    WW = np.zeros((T, N)); cache = {}
    for y, p in P.items():
        a, b = ybounds(y); lo, hi = a - 1, min(b - 1, T)
        for j in p:
            v = VERS[j]; k = (v["U"], v["lb"])
            if k not in cache:
                s = np.where((RANK < v["U"]) & (MOM[v["lb"]] > 0) & np.isfinite(VOL), rnd, -np.inf); o = np.argsort(-s, axis=1)[:, :10].astype(np.int32); o[~np.isfinite(np.take_along_axis(s, o, 1))] = -1; cache[k] = np.ascontiguousarray(o)
            L.weights(T, N, cache[k], MULT.ctypes.data if v["vt"] else None, GATE[v["gate"]], v["K"], v["H"], W); WW[lo:hi] += W[lo:hi] / len(p)
    return sim(WW)[0][a0:]
for n in range(100):
    x = book(rng.random((mon.max() + 1, N))[mon]); g = lambda q: (q.mean() / q.std() * 365 ** .5, (np.prod(1 + q) ** (365 / len(q)) - 1) * 100); out.append((*g(x), *g(x[a22:])))
o = np.array(out); r = np.load(H / "data/chain.npz")["r"]; real = (*g(r), *g(r[a22:]))
for i, k in enumerate(("sharpe all", "cagr all", "sharpe 2022 on", "cagr 2022 on")): print(k, "real", round(real[i], 2), "random mean", round(o[:, i].mean(), 2), "p95", round(np.percentile(o[:, i], 95), 2), "share >= real", (o[:, i] >= real[i]).mean())

"""Round trips behind the Snapback Shield with equal slots: count, buy days, win rate, days held, turnover, average money in use."""
from rebal import *
F = pd.read_pickle(D / "famq_c1_d1.pkl"); _, pk = chain.chain(F[[c for c in F if c[5] > 0]].astype("f8")); C = p["C"].astype("f8"); tr = []; ex = []; seen = {}
for y in range(2006, 2027):
    f, K, kap, g, h, t = pk[y]; key = (f, K, kap, g)
    if key not in seen: s = chain.f3b[f] - np.nan_to_num(Bf - 1) * (chain.GT[g].to_numpy()[:, None] * kap); seen[key] = bookq(s, R, C, K, 2, s0)
    x, w, cd = seen[key]; m = ix.year == y; z = pd.Series(x, ix); v = np.sqrt(np.maximum((z ** 2).rolling(40).mean(), (z ** 2).ewm(halflife=8).mean())).shift(1) * 252 ** .5; ex.append(np.minimum(1, t / v)[m].mean()); on = w > 0
    for i in np.flatnonzero(m):
        for j in np.flatnonzero(on[i] & ~on[i - 1]):
            e = i
            while e < T - 1 and on[e, j]: e += 1
            tr.append((i, j, e - i, np.prod(1 + R[i + 1:e + 1, j]) - 1 - 2 * C[i, j]))
q = pd.DataFrame(tr, columns="i j n r".split()); print("picks", {y: v for y, v in pk.items() if y == 2006 or v != pk.get(y - 1)}); print("round trips", len(q), "buy days", q.i.nunique(), "funds", q.j.nunique(), "win %.1f%%" % (100 * (q.r > 0).mean()), "mean %.2f%% median %.2f%%" % (100 * q.r.mean(), 100 * q.r.median()), "days held median %d" % q.n.median(), "money in use on average %.2f" % np.mean(ex), "winners/losers %.2f" % (q.r[q.r > 0].mean() / -q.r[q.r < 0].mean()))

from am import *
import resource
P = Panel(R=12); print(P.T, P.N, P.idx[-1], "rows", P.off[-1]); F = Grammar(P, 5).many(48); t = time.time(); G, C, N = P.many(F); print("s per formula, 4 threads", round((time.time() - t) / 48, 3))
i = P.idx.searchsorted(pd.Timestamp("2022-01-01")); g, c = G[:, i:].mean(1) / G[:, i:].std(1) * 19.1, C[:, i:].mean(1) * 365; n = N[:, :, i // 5:]; ns = n.mean(2) / n.std(2) * 73**.5
print("null weekly sharpe mean/std", ns.mean().round(2), ns.std().round(2), "real std", g.std().round(2))
for k in range(16): print(round(float(g[k]), 2), "cost/yr", round(float(c[k]), 2), P.txt(F[k])[:150])
# check the C numbers against pandas on one formula: rank(mean(tk,7)) ls
T7 = pd.DataFrame(np.array(P.X[P.names.index("tk")]).T).rolling(7, min_periods=5).mean().where(P.u.T); r = T7.rank(axis=1, pct=False); n = r.notna().sum(axis=1); r = r.sub(.5).div(n, axis=0) - .5; w = r / P.vol.T; w = .5 * w.where(w > 0).div(w.where(w > 0).sum(axis=1), axis=0).fillna(0) + .5 * w.where(w < 0).div(-w.where(w < 0).sum(axis=1), axis=0).fillna(0)
w[(P.u.sum(0) < 15)] = 0; w = w.rolling(7, min_periods=1).sum() / 7; me = np.r_[0, (w.to_numpy()[:-1] * P.net.T[1:]).sum(1)]; f = ([(0, P.names.index("tk"), 0), (O["MEAN"], 7, 0), (O["RANK"], 0, 0)], 0, 0, 7); gr, co, _ = P.score(f)
print("max gap to pandas", np.abs(me - gr)[200:].max(), "corr", np.corrcoef(me[200:], gr[200:])[0, 1]); W = P.book([f], np.ones((1, P.T))); x, tu = P.pnl(W); print("book gap", np.abs(x.to_numpy() - (gr - co))[200:].max()); s = log("check", "mean taker 7", x)
print("MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)

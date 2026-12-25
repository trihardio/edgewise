from v2 import *
print("=====")
for s in "pqrsu": two("nets " + s, np.load(ME / f"data/Wv_{s}_1.npy"))
R = [acct(W, .01, 0, skip=.97, ent=.025, seed=s) for s in range(40)]; S = np.array([xs(r["ret"]) for r in R]); print(f"random .97 and entry 2.5%: turnover {np.mean([r['turn'][i0].mean()*243 for r in R]):.1f} xSh mean {S.mean():.2f} max {S.max():.2f}")
nm = X["names"]; p = pd.Series(edge["pnl"], nm); print("names", (p != 0).sum())
for k in (10, 20):
    w = W.copy(); w[:, np.argsort(-edge["pnl"] )[:k]] = 0; two(f"without best {k} names by log-ish pnl", w)
yy = pd.DataFrame(dict(mine=edge["ret"], lab=lab.reindex(days).fillna(0).to_numpy(), live=base["ret"]), index=days)[i0]; print((100 * ((1 + yy).groupby(yy.index.year).prod() - 1)).round(1).T.to_string())
# daily pnl share in equity at the time

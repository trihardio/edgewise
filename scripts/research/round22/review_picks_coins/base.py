"""Main rebuild: 16 books from 1 January 2022, their average, costs doubled, sides."""
import numpy as np, pandas as pd, json, pick as P
Y = P.w["X"] - P.w["FU"]; DS = np.array([P.spread(np.asarray(P.RK[k], "float32"), Y) for k in range(len(P.F))]); np.save(P.D / "ds.npy", DS)
log = {}; Z = P.scores(DS, log=log); np.save(P.D / "Z.npy", Z); json.dump(log, open(P.D / "t.json", "w"))
for y in log: print(y, "largest |t|:", sorted(log[y].items(), key=lambda x: -abs(x[1]))[:9])
A = {b: P.run(Z[b]) for b in range(16)}; A = pd.DataFrame(A); print("each:", [(c, s) for c, s in ((P.st(A[b])["cagr"], P.st(A[b])["sharpe"]) for b in A)])
m = A.mean(axis=1); A.to_parquet(P.D / "books.parquet"); m.rename("ret").rename_axis("date").to_csv(P.D / "mine.csv"); print("average 16:", P.st(m))
print("2x costs:", P.st(pd.DataFrame({b: P.run(Z[b], mult=2.) for b in range(16)}).mean(axis=1)))
for s in "LS": print(s, "side only:", P.st(pd.DataFrame({b: P.run(Z[b], side=s) for b in range(16)}).mean(axis=1)))
l = pd.read_csv(P.H.parent / "picks_coins/returns_coin_pick_book.csv", parse_dates=["date"]).set_index("date").ret; l.index = pd.DatetimeIndex(l.index).tz_localize(None); print("lab file:", len(l), l.index[0], l.index[-1], P.st(l[l.index.year >= 2022]))
for k in (-1, 0, 1): x = pd.concat([m, l.shift(k)], axis=1).dropna(); print("shift", k, "corr daily %.3f" % x.corr().iloc[0, 1], "weekly %.3f" % x.resample("W").sum().corr().iloc[0, 1])
N = pd.DataFrame({b: P.run(Z[b], net=True) for b in range(16)}); N.to_parquet(P.D / "books_net.parquet"); m = N.mean(axis=1); m.rename("ret").rename_axis("date").to_csv(P.D / "mine_net.csv"); print("with netting of exits against entries:", P.st(m)); print("  at 2x:", P.st(pd.DataFrame({b: P.run(Z[b], net=True, mult=2.) for b in range(16)}).mean(axis=1))); print("  each:", sorted(P.st(N[b])["cagr"] for b in N))
x = pd.concat([m, l], axis=1).dropna(); print("netted against the lab: daily corr %.3f" % x.corr().iloc[0, 1])

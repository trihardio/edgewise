"""Listing Short 2 on 2025-10-10: gross on the day, and the loss if every short sat at its high while the hedge sat at its low (own read of the reviewer's engine)."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "review_shorts"))
import a3 as A, numpy as np, pandas as pd
G = []
for Y, g in A.pk:
    s = A.pick(A.c, g[0], g[1], g[2], g[4]); t = A.trades(s, **A.EX[g[3]]); r, gr = A.book(t, A.mix); q = pd.Series(gr, r.index)[str(Y)]; G.append(q)
    if Y == 2025: T, eq = t, (1 + r).cumprod()
G = pd.concat(G); print("short gross mean %.2f 95th %.2f max %.2f, on 2025-10-10 %.2f" % (G.mean(), G.quantile(.95), G.max(), G["2025-10-10"]))
d = (pd.Timestamp("2025-10-10", tz="UTC") - A.D0).days; h0 = A.E0 * 24 + d * 24; up = []
for r in T.itertuples():
    k = d - r.day
    if 0 <= k < len(r.val) and r.val[k] != 0:
        x = A.X[A.M.i0[r.k]:A.M.i1[r.k]]; x = x[(x[:, 0] >= h0) & (x[:, 0] < h0 + 24)]
        if len(x): up.append((x[:, 2].max() / x[0, 1] - 1, x[:, 3].min() / x[0, 1] - 1))
u = np.array(up); print("open shorts", len(u), "mean worst high %.1f%%, mean low %.1f%%" % tuple(100 * u.mean(0)))
P = H.parents[1] / "round17/data"; o, l, q = (pd.read_parquet(P / f"{k}.parquet") for k in ("open", "low", "qv")); t = pd.Timestamp("2025-10-10", tz=o.index.tz)
c = o.columns[o.loc[t].notna() & (o.notna().cumsum().loc[t] > 180)]; top = q[c][:t].iloc[:-1].tail(30).mean().nlargest(60).index; low = l.loc[t] / o.loc[t] - 1
print("hedge at its low: alts %.1f%%, BTC %.1f%%" % (100 * low[top].mean(), 100 * low["binance:BTCUSDT"]))

"""Metals around the long auctions: every direction allowed, chosen yearly from the past, with the same shifted-calendar luck check."""
import numpy as np, pandas as pd, cal, clock, book, warnings; warnings.filterwarnings("ignore")
from book import I, r, ro, bill, net, st, sh
au = clock.A[~clock.A.tips].d; au = au[au.isin(I)]; G = {}
for u in (0, 2, 3, 4, 5):
    for su in ((1, -1) if u else (0,)):
        for v in (0, 1, 3, 5):
            for sv in ((1, -1) if v else (0,)):
                if u or v: w = pd.Series(0., I); w[cal.around(I, au, 1, v) if v else pd.Series(False, I)] = sv; w[cal.around(I, au, -u, 0) if u else pd.Series(False, I)] = su; G[(u, su, v, sv)] = w
print(len(G), "versions"); rng = np.random.default_rng(5); Y = I.year.values; W = np.column_stack([w.values for w in G.values()]); cost = np.abs(np.diff(W, axis=0, prepend=0)) * .0005 + np.clip(-W, 0, None) * .005 / 252
def quick(R, pick, y0):
    P = W * R[:, None] - cost; x = []
    for y in range(y0, 2027): h = P[Y < y]; s = h.mean(0) / h.std(0); b = np.argsort(-s)[:pick]; j = Y == y; x.append((W[j][:, b].mean(1) * R[j]) - cost[j][:, b].mean(1))
    x = np.concatenate(x); return x.mean() / x.std() * 252 ** .5
c20 = pd.read_parquet(cal.D / "clock20.parquet").reindex(I).fillna(0)
for s, y0 in (("GLD", 2009), ("SLV", 2010)):
    R = r[s].fillna(0).values
    for p in (1, 5): d = [quick(np.roll(R, int(k)), p, y0) for k in rng.integers(30, len(R) - 30, 300)]; q = quick(R, p, y0); print(f"{s} best {p}: excess sharpe {q:.2f}, shifted mean {np.mean(d):.2f}, 95th {np.quantile(d, .95):.2f}, share above {np.mean(np.array(d) >= q):.3f}")
    c, w, log = book.chain({k: v.to_frame(s) for k, v in G.items()}, r, y0, pick=5); c2, _, _ = book.chain({k: v.to_frame(s) for k, v in G.items()}, r, y0, fee=2, pick=5); print("   ", st(c), "\n    2x", st(c2, 0), "| corr with the clock", round(c.corr(net(c20, r)), 2), "| picks", log[y0][0], log[2018][0], log[2026][0]); w.to_parquet(cal.D / f"metal_{s}.parquet")
u = pd.concat([c20, pd.read_parquet(cal.D / "metal_GLD.parquet").reindex(I).fillna(0) * .5, pd.read_parquet(cal.D / "metal_SLV.parquet").reindex(I).fillna(0) * .25], axis=1); u = u.div(u.abs().sum(axis=1).clip(lower=1), axis=0); print("clock and metals, gross at most 1x", st(net(u, r)["2010":])); print("  2x", st(net(u, r, 2)["2010":], 0)); print("clock alone", st(net(c20, r)["2010":], 0))

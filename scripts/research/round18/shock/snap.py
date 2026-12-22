"""Part 2b map: long the top alts, short BTC, after a shock. Trades at the open of the hour after the event hour. Design only."""
import sys
import numpy as np
import pandas as pd
import events as V
from flow import shift_luck
mode = sys.argv[1] if len(sys.argv) > 1 else "design"
M = V.Mkt(mode); E = V.market(M)
rk = pd.DataFrame(np.where(M.top, M.med, np.nan)).rank(axis=1, ascending=False).to_numpy()
maj = np.isin(np.char.partition(M.cols, ":")[:, 2], ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"])
lo, hi = M.idx.searchsorted(pd.Timestamp("2020-09-01", tz="UTC")), M.n - 80
q = M.idx.quarter.to_numpy() % 2 == 1; yr = M.idx.year.to_numpy(); rng = np.random.default_rng(9); rows = []
O = pd.DataFrame(M.o).ffill(limit=6).to_numpy()
for k in (6, 24, 72):
    f = np.full_like(O, np.nan); f[: -1 - k] = O[1 + k:] / O[1: -k] - 1
    for N in (20, 80):
        u = (rk <= N) & np.isfinite(f); u[:, M.btc] = False
        a = np.where(u, f, 0).sum(1) / np.maximum(u.sum(1), 1); b = f[:, M.btc]
        for nm, y in (("alts - BTC", a - b), ("alts", a)):
            y = y * 100
            for e, ev in E.items():
                ev = ev[(ev >= lo) & (ev < hi)]; v = y[ev]; L = shift_luck(y, ev, lo, hi, rng, 500)
                rows.append((nm, N, k, e, len(v), v.mean(), np.median(v), np.nanmean(y[lo:hi]), v.mean() / v.std() * len(v) ** .5, (L <= v.mean()).mean() * 100, v[q[ev]].mean(), v[~q[ev]].mean(), *[v[yr[ev] == Y].mean() for Y in sorted(set(yr[lo:hi]))]))
r = pd.DataFrame(rows, columns=["trade", "N", "hold_h", "event", "n", "mean", "median", "usual", "t", "luck", "odd", "even", *map(str, sorted(set(yr[lo:hi])))])
r.to_csv(V.H / f"out/map_snap_{mode}.csv", index=False)
print("costs of a round trip in a shock, % of one leg: alts 0.40, BTC 0.18, pair 0.58"); print(r[(r.trade == "alts - BTC") & (r.N == 20) & (r.hold_h > 6)].drop(columns=["trade", "N"]).round(2).to_string(index=False))

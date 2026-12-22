"""Edge map of the spot-perp gap on closed hourly bars. An event = the first close with the gap past X after 24 hours without one.
Shows how much is left at the next open and after 1..72 hours. Writes edge_map.csv, freq.csv."""
import numpy as np
import pandas as pd
from common import H, Panel

P = Panel("design", "po pc so sc pr fr")
g, go = P.pc / P.sc - 1, P.po / P.so - 1
tier, yr = P.tier(), P.idx.year.to_numpy()
T = {0: "1-40", 1: "41-100", 2: "101-250", 3: "251+", -1: "new"}
ok = np.isfinite(g)
rows = []
for y in range(2020, 2024):
    for k in T:
        m = ok[yr == y] & (tier[yr == y] == k)
        x = g[yr == y][m]
        if len(x) > 1000:
            rows.append(dict(year=y, tier=T[k], coin_years=round(len(x) / 8766, 1), **{f">{t}%": round((x > t / 100).sum() / len(x) * 8766, 1) for t in (.3, .5, 1, 2, 3)},
                             **{f"<-{t}%": round((x < -t / 100).sum() / len(x) * 8766, 1) for t in (.3, .5, 1, 2, 3)}))
f = pd.DataFrame(rows)
f.to_csv(H / "freq.csv", index=False)
print("hours a coin-year with the closing gap past the level"); print(f.to_string(index=False))


def events(cond, gap=24):
    ev = []
    for j in range(cond.shape[1]):
        last = -10**9
        for t in np.flatnonzero(cond[:, j]):
            if t - last >= gap and t < len(cond) - 80:
                ev.append((t, j))
            last = t
    return np.array(ev).reshape(-1, 2)


rows = []
for sgn in (1, -1):
    for x in (.003, .005, .01, .02, .03):
        for conf in (0, 1):
            c = ok & (sgn * g > x)
            if conf:
                c &= sgn * P.pr > x / 2                                   # the order-book premium agrees, so not one stale print
            e = events(c)
            if len(e) < 5:
                continue
            t, j = e[:, 0], e[:, 1]
            n0 = sgn * go[t + 1, j]
            d = dict(side="perp above" if sgn > 0 else "perp below", x=x * 100, premium_ok=conf, n=len(e), coins=len(set(j)), days=len(set(t // 24)), at_close=np.nanmean(sgn * g[t, j]) * 100, next_open=np.nanmean(n0) * 100, next_open_med=np.nanmedian(n0) * 100)
            for h in (1, 4, 8, 24, 72):
                d[f"left_{h}h"] = np.nanmean(sgn * go[t + 1 + h, j]) * 100
                pnl = (P.so[t + 1 + h, j] / P.so[t + 1, j] - P.po[t + 1 + h, j] / P.po[t + 1, j]) * sgn
                d[f"gain_{h}h"] = np.nanmean(pnl) * 100
            rows.append(d)
m = pd.DataFrame(rows)
m.to_csv(H / "edge_map.csv", index=False)
print("\nevents: gap in % (left = gap still open, gain = pair profit from the next open, before cost)")
print(m.round(2).to_string(index=False))

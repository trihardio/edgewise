"""Coin-level guard on the Flow Book: close a short right after that coin's own DUMP bar, stay out n hours (optionally longs after nothing). dump.py design"""
import sys
import numpy as np
import pandas as pd
import events as V, flow as F
from overlay import stat, START
H = V.H; mode = sys.argv[1]
M = V.Mkt(mode); C = V.coin(M); h, full, g, w, side = F.hourly(M, mode); n = len(h); wh = np.repeat(w[: n // 24], 24, 0); lo = h.index.searchsorted(START)


def over(ev, hrs, sd=-1, k=1.0, g=g, wh=wh):
    p = h.pnl.to_numpy().copy(); used = 0; done = {}
    for i, j in ev:
        a, b = i + 1, min(i + 1 + hrs, n)
        a = max(a, done.get(j, 0))
        if a >= b: continue
        m = wh[a:b, j] * sd > 0
        if not m[0]: continue
        done[j] = b; used += 1; p[a:b] -= g[a:b, j] * m
        x = abs(wh[a, j]); p[a] -= k * x * (2 * side[j] - 5e-4); p[b - 1] -= k * x * side[j]      # rebalancing cost inside the window is left in: conservative
    return p, used


if __name__ == "__main__":
    rng = np.random.default_rng(2); D = C["DUMP"]; D = D[(D[:, 0] >= lo) & (D[:, 0] < n - 2)]; P = C["PUMP"]; P = P[(P[:, 0] >= lo) & (P[:, 0] < n - 2)]
    b = stat(h.pnl.to_numpy(), h.index); print("BASE sr %.2f yr %.1f dd %.1f" % b[:3]); rows = []
    for nm, ev, hrs, sd in (("cover short after its DUMP 24h", D, 24, -1), ("cover short after its DUMP 72h", D, 72, -1), ("cover short after its PUMP 24h", P, 24, -1)):
        p, used = over(ev, hrs, sd); s = stat(p, h.index); s2 = stat(over(ev, hrs, sd, 2.0)[0], h.index); R = []
        for z in rng.integers(48, n - lo - 48, 200):
            e2 = ev.copy(); e2[:, 0] = lo + (ev[:, 0] - lo + z) % (n - lo - 2); R.append(stat(over(e2[np.argsort(e2[:, 0])], hrs, sd)[0], h.index)[0])
        x = (s[3] - b[3]) * 100; q = x.index.quarter % 2 == 1
        rows.append(dict(version=nm, covers=used, days=int((x != 0).sum()), sr=s[0], yr=s[1], dd=s[2], sr2x=s2[0], rand_p95=np.percentile(R, 95), gain_total=x.sum(), best_day=x.max(), without_best_day=x.sum() - x.max(), best5=x.nlargest(5).sum(), odd=x[q].sum(), even=x[~q].sum(), **{str(y): v for y, v in x.groupby(x.index.year).sum().items()}))
    o = pd.DataFrame(rows); o.to_csv(H / f"out/dump_{mode}.csv", index=False); print(o.round(2).T.to_string())

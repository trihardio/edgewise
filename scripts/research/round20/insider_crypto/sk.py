"""GMX smart money, step 1: every account's marked profit per day, skill known at each month start, and what the group holds afterwards.

Look 1 (persistence): do accounts ranked on profit up to month m earn in month m+1?
Look 2 (signal): net position of the best and of the worst accounts per coin at each 4-hour open, against the coin's next return.
"""
import json
import sys

import numpy as np
import pandas as pd

from ev import D, panel
from gmxlib import START, build

if "build" in sys.argv or not (D / "gmx_moves.parquet").exists():
    build()
d = pd.read_parquet(D / "gmx_moves.parquet")
coins = json.load(open(D / "gmx_coins.json"))
o, f, q = panel()
o = o[o.index >= START]
P = o[coins].ffill().to_numpy(float)
idx = o.index
NA, NC, NT = int(d.ai.max()) + 1, len(coins), len(idx)
last = int(d.b.max())
B, A, C, Q = (d[x].to_numpy() for x in ("b", "ai", "c", "dq"))

# intervals: account-coin net tokens between changes
z = d.groupby(["ai", "c", "b"], sort=True).dq.sum().reset_index()
z["q"] = z.groupby(["ai", "c"]).dq.cumsum()
z["e"] = z.groupby(["ai", "c"]).b.shift(-1).fillna(last).astype(int)
# marked profit per account and day: split each interval at the day opens (bar % 6 == 0; bar 0 is 00:00)
day_b = np.arange(0, NT, 6)
ND = len(day_b)
a, c, b, e, qq = (z[x].to_numpy() for x in ("ai", "c", "b", "e", "q"))
u = np.abs(qq) * np.nan_to_num(P[np.minimum(b, NT - 1), c]) > 5000  # tiny leftovers are not positions
a, c, b, e, qq = a[u], c[u], b[u], e[u], qq[u]
d0, d1 = b // 6, np.maximum(b, e - 1) // 6
n = d1 - d0 + 1
rep = np.repeat(np.arange(len(a)), n)
dd = np.repeat(d0, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
s0 = np.maximum(dd * 6, b[rep])
s1 = np.minimum(dd * 6 + 6, np.minimum(e[rep], NT - 1))
pnl = qq[rep] * (P[s1, c[rep]] - P[s0, c[rep]])
exp = np.abs(qq[rep]) * P[s0, c[rep]] * (s1 - s0) / 6
ok = np.isfinite(pnl)
X = pd.DataFrame(dict(a=a[rep][ok], d=dd[ok], pnl=pnl[ok], ex=exp[ok])).groupby(["a", "d"]).sum().reset_index()
X.to_parquet(D / "gmx_daily.parquet")
print("account-days", len(X), "all accounts' marked profit $M", round(X.pnl.sum() / 1e6, 1), "mean gross $M", round(X.groupby("d").ex.sum().mean() / 1e6, 1), flush=True)

# month starts
mon = pd.date_range(START, idx[last], freq="MS")
md = ((mon - START).days).to_numpy()
rows = []
for m in range(4, len(mon) - 1):
    h = X[X.d < md[m]]
    fut = X[(X.d >= md[m]) & (X.d < md[m + 1])].groupby("a")[["pnl", "ex"]].sum()
    g = h.groupby("a").agg(pnl=("pnl", "sum"), ex=("ex", "sum"), n=("d", "size"), sd=("pnl", "std"), mu=("pnl", "mean"))
    g = g[g.n >= 15]
    g["t"] = g.mu / g.sd * g.n ** .5
    g["roi"] = g.pnl / g.ex
    r = h[h.d >= md[m] - 90].groupby("a").pnl.sum()
    g["p90"] = r.reindex(g.index).fillna(0)
    j = g.join(fut, rsuffix="_f", how="inner")
    for s in ("pnl", "t", "roi", "p90"):
        k = j[s].rank(pct=True)
        for nm, w in (("top10%", k > .9), ("bot10%", k <= .1), ("top100", j[s].rank(ascending=False) <= 100), ("bot100", j[s].rank() <= 100)):
            v = j[w]
            rows.append((m, s, nm, v.pnl_f.sum() / v.ex_f.sum() * 1e4, (v.pnl_f > 0).mean(), v.pnl_f.sum() / 1e6, len(v)))
R = pd.DataFrame(rows, columns="m score group bp hit musd n".split())
print("next month: profit in bp of position a day (t over months), share of accounts up, total $M")
for (s, g), v in R.groupby(["score", "group"]):
    print(f"{s:4s} {g:7s} {v.bp.mean():+6.1f} ({v.bp.mean() / v.bp.std() * len(v) ** .5:+.1f}) hit {v.hit.mean():.2f} {v.musd.sum():+8.1f}M n~{v.n.mean():.0f}")

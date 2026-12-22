"""Edge map of every fact, design years only. edge_map.py [top] -> out/edge_map_top<top>.csv

Long the top fifth, short the bottom fifth, equal weight, next open to h days later, funding included, before costs.
Every day starts a trade, so the t-stat uses T / h independent dates. Cost = 0.60% x share of names replaced.
`rho_fb` = correlation of the pair's daily one-day returns with the Flow Book's daily P&L.
"""
import sys

import numpy as np
import pandas as pd

import facts as X

top = int(sys.argv[1]) if len(sys.argv) > 1 else 80
B, WF = X.flow_book()
F = X.features(B, "design")
F |= {f"sup_{k}": v for k, v in X.supply(B.P["close"].index, B.P["close"].columns).items()}
fb = B.pnl(WF)["2020-09":]
U = (B.med.rank(axis=1, ascending=False) <= top) & (B.med >= 2e6) & (B.F["age"] >= 30)
net1 = B.net.shift(-1).where(B.P["close"].notna())     # signal at day t's close, held over day t+1
rows = []
for h in (3, 7, 14):
    y = X.K.E.fwd(B.P, h).where(U)
    y = y[(y.index >= "2020-09-01") & (y.index < X.SEAL - pd.Timedelta(days=h + 1))]
    for k, f in F.items():
        x = f.reindex(y.index).where(y.notna())
        x = x[x.notna().sum(axis=1) >= 25]
        if len(x) < 200:
            continue
        yy = y.reindex(x.index)
        rk = x.rank(axis=1, pct=True)
        yr = yy.where(x.notna()).rank(axis=1, pct=True)
        ic = rk.corrwith(yr, axis=1)
        L, S = rk > .8, rk <= .2
        avg = yy.where(x.notna()).mean(axis=1)
        lo, sh = yy.where(L).mean(axis=1) - avg, avg - yy.where(S).mean(axis=1)
        ls = lo + sh
        t = lambda s: s.mean() / s.std() * np.sqrt(len(s) / h)  # noqa: E731
        turn = 1 - (L & L.shift(h)).sum(axis=1)[h:].sum() / L.sum(axis=1)[h:].sum()
        od = X.K.odd(ls.index)
        n1 = net1.reindex(x.index)
        d1 = (n1.where(L).mean(axis=1) - n1.where(S).mean(axis=1)).shift(1)
        yrs = ls.groupby(ls.index.year).mean() * 100
        rows.append((k, h, len(x), ic.mean(), t(ic), ls.mean() * 100, t(ls), ls[od].mean() * 100, ls[~od].mean() * 100,
                     lo.mean() * 100, sh.mean() * 100, turn, .6 * turn, abs(ls.mean() * 100) / (.6 * turn), d1.corr(fb),
                     " ".join(f"{str(a)[2:]}:{v:+.1f}" for a, v in yrs.items())))
c = "fact h days ic t_ic ls% t_ls odd% even% long% short% turn cost% x_cost rho_fb by_year".split()
d = pd.DataFrame(rows, columns=c)
d.to_csv(X.HERE / f"out/edge_map_top{top}.csv", index=False)
print(len(d), "cells written")

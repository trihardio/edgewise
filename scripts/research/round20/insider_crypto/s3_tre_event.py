"""Treasury sends as events: short the coin after its treasury lost over x% of its own tokens in n days."""
import itertools

import numpy as np
import pandas as pd

from ev import D, panel
from evbook import Sim
from stats import log, st, yr

R = pd.read_parquet(D / "treasury_own.parquet")
R["day"] = pd.to_datetime(R.t, unit="s").dt.normalize()
q = R.groupby(["day", "coin"]).qty.last().unstack().resample("D").last().ffill(limit=5)
o, f, v = panel()
k = o.index >= "2023-02-01"
S = Sim(o[k], f[f.index >= "2023-02-01"], v[k], 1e6)


def evs(n, cut, side=-1, grow=False):
    c = q / q.shift(n) - 1
    s = (c > cut) & (c < 9) if grow else (c < -cut) & (c > -.9)
    e = (s & ~s.shift(1, fill_value=False)).stack()
    e = e[e].reset_index()[["day", "coin"]]
    return pd.DataFrame(dict(t=e.day + pd.Timedelta("1D23h"), coin=e.coin, side=side))  # traded at 00:00 two days after the date


V = {}
for n, cut, h, hd in itertools.product((1, 3, 7), (.01, .02, .05), (18, 42, 84, 180), (True, False)):
    V[f"tre|{n}|{cut}|{h}|{hd}"] = S.run(evs(n, cut), h, hedge=hd)
V = pd.DataFrame(V)
T = pd.DataFrame({c: st(V[c]) for c in V}).T
log("treasury_event", [dict(name=c, **T.loc[c]) for c in T.index])
print("versions", len(T), "median Sharpe hedged", T[T.index.str.endswith("True")].sh.median(), "unhedged", T[T.index.str.endswith("False")].sh.median())
for c in T.sh.sort_values(ascending=False).index[:5]:
    print(c, T.loc[c].to_dict(), yr(V[c]))
d, tr = S.run(evs(7, .02), 42, detail=True)
print("7d/2%/7 days hedged:", len(tr), "trades", tr.coin.nunique(), "coins, avg %.2f%% median %.2f%% win %.2f" % (tr.r.mean() * 100, tr.r.median() * 100, (tr.r > 0).mean()))
print(tr.groupby("coin").r.agg(["size", "mean"]).sort_values("size", ascending=False).head(12).round(3).T.to_string())
g = S.run(evs(7, .02, grow=True, side=1), 42, detail=True)[1]
print("treasury grew, long:", len(g), "avg %.2f%%" % (g.r.mean() * 100))
rng = np.random.default_rng(0)
e = evs(7, .02)
nul = []
for _ in range(200):  # same coins, random dates in each coin's own life
    t = [rng.choice(q.index[q[c].notna()][:-10]) for c in e.coin]
    nul.append(S.run(e.assign(t=pd.to_datetime(t) + pd.Timedelta("1D23h")), 42, detail=True)[1].r.mean())
print("same coins, random dates: mean %.2f%%, share as good %.3f" % (np.mean(nul) * 100, np.mean(np.array(nul) >= tr.r.mean())))

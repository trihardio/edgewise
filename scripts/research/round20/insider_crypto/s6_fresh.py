"""One-shot test of the rule written down in NOTES.md, on BlockBeats posts before August 2024 (and, with `all`, the whole chain of years).

Usage: s6_fresh.py fresh | all
"""
import sys

import numpy as np
import pandas as pd

from ev import D, panel
from evbook import MAJ, Sim
from parse import events
from stats import log, st, yr
from zh import events_zh

mode = sys.argv[1]
Z = events_zh("theblockbeats")
if mode == "fresh":
    E = Z[Z.t < "2024-08-05"]
else:
    E = pd.concat([Z, events("lookonchainchannel"), events("OnchainLens"), events_zh("ai_9684xtpa")])
E = E.sort_values("t").reset_index(drop=True)
o, f, v = panel()
lo = E.t.min().normalize() - pd.Timedelta("45D")
hi = E.t.max() + pd.Timedelta("20D")
o, f, v = (x[(x.index >= lo) & (x.index < hi)] for x in (o, f, v))
S = Sim(o, f, v, 2e6)
E = E[E.coin.isin(o.columns) & ~E.coin.isin(MAJ) & (E.t < o.index[-2])].reset_index(drop=True)
i = np.minimum(o.index.searchsorted(E.t), len(o) - 1)
c = o.columns.get_indexer(E.coin)
E["p7"], E["sd"], E["rel"] = S.past[i, c], S.sd[i, c], E.usd / S.vol[i, c]
E.to_parquet(D / f"events_{mode}.parquet")
X = E[(E.side < 0) & ~E.perp]


def main_rule(x, cost=1.0, delay=0):
    return sum(S.run(x, h, w=.1, hedge=hd, risk=.05, cost=cost, delay=delay) for h in (42, 84) for hd in ("btceth", "twins")) / 4


m = main_rule(X)
m = m[(m.index >= E.t.min().normalize()) & (m.index <= E.t.max())]
print(mode, "events", len(E), "spot sells", len(X), X.t.min().date(), X.t.max().date(), "by year", X.groupby(X.t.dt.year).size().to_dict())
print("MAIN RULE", st(m), yr(m), "| 2x cost", st(main_rule(X, 2)[m.index]), "| a day late", st(main_rule(X, delay=6)[m.index]))
m.rename("ret").rename_axis("date").to_csv(D / f"main_{mode}.csv")
log(f"fresh_{mode}", [dict(name="main rule", **st(m))])


def line(k, x):
    if len(x) < 15:
        return
    t, u = S.run(x, 42, detail=True)[1], S.run(x, 42, detail=True, hedge="twins")[1]
    print(f"{k:14s} n={len(t):4d} avg {t.r.mean() * 100:+.2f}% med {t.r.median() * 100:+.2f}% t {t.r.mean() / t.r.std() * len(t) ** .5:+.1f} win {(t.r > 0).mean():.2f} | twins {u.r.mean() * 100:+.2f}% t {u.r.mean() / u.r.std() * len(u) ** .5:+.1f}")


line("H1 plain", X)
line("H2 hot >20%", X[X.p7 > .2])
line("H2 the rest", X[X.p7 <= .2])
line("H3 team/fund", X[X.team])
line("H3 the rest", X[~X.team])
line("wild >8%", X[X.sd > .08])
line("calm", X[X.sd <= .08])
line("reported buys", E[(E.side > 0) & ~E.perp].assign(side=-1))
for y in sorted(X.t.dt.year.unique()):
    line(str(y), X[X.t.dt.year == y])
tr = S.run(X, 42, detail=True)[1]
rng = np.random.default_rng(0)
n1, n2 = [], []
for _ in range(100):
    e1 = X.assign(t=X.t + pd.to_timedelta(rng.uniform(-45, 45, len(X)), unit="D"))
    n1.append(S.run(e1[(e1.t > o.index[0]) & (e1.t < o.index[-1])], 42, detail=True)[1].r.mean())
    cc = []
    for t, cn in zip(X.t, X.coin):
        a = min(o.index.searchsorted(t), len(o) - 1)
        k = S.twins(a, o.columns.get_loc(cn))
        cc.append(o.columns[rng.choice(k)] if len(k) else cn)
    n2.append(S.run(X.assign(coin=cc), 42, detail=True)[1].r.mean())
for nm, n in (("same coin, date moved up to 45 days", n1), ("same date, look-alike coin", n2)):
    print(f"   luck, {nm}: avg {np.mean(n) * 100:+.2f}%, share as good {np.mean(np.array(n) >= tr.r.mean()):.2f}")

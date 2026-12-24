"""Stress of the fixed 5+5 book (mixed ranks, equal weight, $50m+, Nasdaq-listed and all): emergency stops, names that vanished later, hard-to-borrow proxies, costs, delay, chance of ruin."""
import numpy as np, pandas as pd
import book4 as B
from book2 import D, sr, dd, line
a = B.a.merge(pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "o", "h", "l", "c", "prv", "pday"]), on=["sym", "d"], suffixes=("", "_"))
n = pd.read_csv(D / "nasdaqlisted.txt", sep="|"); t = pd.read_csv(D / "otherlisted.txt", sep="|"); alive = set(n.Symbol.dropna()) | set(t["ACT Symbol"].str.replace(".", "-").dropna()); a["gone"] = ~a.sym.isin(alive)
def run(u, k=5, st=None, side=.0005, slip=.005):
    s, l = B.legs(u, "mix", k); s, l = s.copy(), l.copy(); rs, rl = s.c / s.o - 1, l.c / l.o - 1
    if st: rs = rs.where(s.h / s.o - 1 < st, st + slip); rl = rl.where(l.l / l.o - 1 > -st, -st - slip)
    return ((-rs.groupby(s.d).mean() + rl.groupby(l.d).mean()) / 2 - 2 * side).dropna()
for nm, u in (("NDX", a[a.nq]), ("ALL", a)):
    print("\n==", nm); line(run(u), "5+5 equal"); 
    for st in (.05, .1, .15, .2, .3): line(run(u, st=st), f"stop {st:.0%} (+0.5% slip)")
    line(run(u, side=.00075), "0.075% a side"); line(run(u, side=.0002), "0.02% a side")
    for f, q in {"no $50-100m shorts up 50% in a month": ~((u.r20 > .5) & (u.adv < 1e8)), "no ATR over 10%": u.atr < .1, "no volume 4x yesterday": ~(u.prv > 4), "price $10+": u.raw >= 10, "without names gone since": ~u.gone}.items(): line(run(u[q]), f)
s, l = B.legs(a, "mix", 5)
for nm, v, sd in (("short", s, -1), ("long", l, 1)): r = v[v.d >= pd.Timestamp(2022, 1, 1)]; print(nm, "since 2022, names that vanished later:", len(r[r.gone]), "gain bps", round((sd * r[r.gone].oc).mean() * 1e4, 1), "others", len(r[~r.gone]), round((sd * r[~r.gone].oc).mean() * 1e4, 1))
z = run(a[a.nq]); rng = np.random.default_rng(0)
for lev in (1, 2, 4): p = np.array([dd(pd.Series(lev * np.concatenate([z.values[j:j + 10] for j in rng.integers(0, len(z) - 10, 76)]))) for _ in range(1500)]); print(f"{lev}x, 3 years, blocks of 10 days: median drawdown {np.median(p):.0%}, chance of losing half {(p < -.5).mean():.1%}")
b = z.rolling(252).apply(lambda x: (1 + x).prod() - 1, raw=True).dropna(); print("worst 12 months", round(b.min(), 3), "share of 12-month windows up", round((b > 0).mean(), 3)); print("first half / second half Sharpe", round(sr(z[z.index.year < 2020]), 2), round(sr(z[z.index.year >= 2020]), 2), "last 12 months", round((1 + z.iloc[-252:]).prod() - 1, 3), round(sr(z.iloc[-252:]), 2), "last 3 months", round((1 + z.iloc[-63:]).prod() - 1, 3))

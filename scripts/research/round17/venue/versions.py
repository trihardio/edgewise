"""versions.csv: every rule version run, one row each; and the deflated Sharpe ratio of the two frozen books on their design window."""
from statistics import NormalDist
from rules import *
import final
F = {"dated_design.csv": "2a 2b", "swap_design.csv": "2c", "route1_design.csv": "1 and 5", "route7_design.csv": "7", "route7b_design.csv": "7", "routeA2_design.csv": "1 5 7", "route_hl_design.csv": "1h", "slots_design.csv": "4 sizes"}
fr = []
for f, r in F.items():
    d = pd.read_csv(HERE / f)
    if "route" in d:
        d = d.rename(columns={"route": "sub"})
    d.insert(0, "route", r); d.insert(1, "file", f)
    fr.append(d)
o = lambda r, **k: dict(route=r, **k)  # noqa: E731    printed-only runs (t1.py, map3.py), figures copied from their output
fr.append(pd.DataFrame([o("3", file="map3.py", sub="binance", pay=p, n_yr=n / 1.446, yr=y) for p, n, y in ((4, 5, None), (6, 16, -.1), (9, 35, -.7))] + [o("3", file="map3.py", sub="bybit", pay=p, n_yr=n / 1.963, yr=y) for p, n, y in ((4, 9, None), (6, 14, .3), (9, 22, .1))]
                       + [o("1 5 7", file="t1.py", sub=f"universe {u}", N=7, pay=p, lo=-4, gate=0, cn=1, slots=5, lev=1, yr=y) for u, ys in (("all", (6.8, 7.7, 8.1)), ("40", (6.9, 7.8, 8.4)), ("60", (6.9, 7.8, 8.2))) for p, y in zip((3, 4, 6), ys)]))
v = pd.concat(fr, ignore_index=True)
v = v[[c for c in ("route", "file", "sub", "mk", "coins", "book", "N", "hi", "h", "pay", "lo", "gate", "cn", "nx", "maxd", "early", "slots", "lev", "n_yr", "green", "win", "need", "net", "yr", "odd", "even", "yr_odd", "yr_even", "yr2x", "dd", "sharpe") if c in v]]
v.to_csv(HERE / "versions.csv", index=False)
print(len(v), v.groupby("route").size().to_dict())
n, sr = len(v), v.sharpe.dropna() / 365 ** .5
nd = NormalDist()
g = .5772156649
top = sr.std() * ((1 - g) * nd.inv_cdf(1 - 1 / n) + g * nd.inv_cdf(1 - 1 / (n * np.e)))
for b in "AB":
    va, vb, _, A, S, _ = final.BOOKS[b]
    P = final.get(b, S, False)
    p, m, _ = book(trades(P, va, vb, **final.FROZEN), A, S, *final.SIZE[b])
    s = p.mean() / p.std()
    z = (s - top) * (len(p) - 1) ** .5 / (1 - p.skew() * s + (p.kurt() + 2) / 4 * s * s) ** .5
    print(b, "daily Sharpe", round(s, 3), "best-of-N by luck", round(top, 3), "deflated Sharpe probability", round(nd.cdf(z), 3), "days", len(p))

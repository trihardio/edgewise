"""Last checks. A: is the venue book only a few pumped coins? B: stops and sizes for the team book, and its worst trades. C: the two together."""
import numpy as np
import pandas as pd

import o3_venues as v3
from ev import D, H
from evbook import Sim
from o2lib import average, facts, rk
from stats import ex_best, log, st, yr

P, R, mem, F = v3.P, v3.R, v3.mem, v3.F
s = lambda x: x[(x.index >= "2023-11-01") & (x.index < "2026-12-23")]
print("STEP5")


def add(vs, m, need):
    return {k: rk(sum(F[v][k].fillna(0) for v in vs).where(m & (sum(F[v][k].notna().astype(int) for v in vs) >= need))) for k in F["binance"]}


age = P.notna().cumsum()
fund = (R - ((P.shift(-1) / P - 1).clip(-.9, 3)).fillna(0))
wild = np.log(P / P.shift(1)).rolling(30, min_periods=10).std().shift(1)
two = add(("binance", "gate"), mem, 2)
rows = {"Binance + Gate": (two, R), "each coin-day cut at 30%": (two, R.clip(-.3, .3)), "each coin-day cut at 15%": (two, R.clip(-.15, .15)),
        "coins with 1 year of prices": (add(("binance", "gate"), mem & (age > 365), 2), R),
        "without the wildest fifth": (add(("binance", "gate"), mem & (wild.where(mem).rank(axis=1, pct=True) < .8), 2), R),
        "without coins whose funding was over 0.5% a day": (add(("binance", "gate"), mem & (fund.shift(1).abs().rolling(3).max() < .005), 2), R)}
for k, (C, r) in rows.items():
    m = s(average(C, r))
    print(f"{k:48s}", st(m), yr(m), "| 2x", st(s(average(C, r, .003)))["cagr"], "| before Oct 2025", st(m[m.index < "2025-10-01"])["cagr"])
    if k == "Binance + Gate":
        bg = m
m, V, W = average(two, R, each=True)
c = s(pd.DataFrame(W, P.index, P.columns) * R)
for y in (2024, 2025, 2026):
    z = c[c.index.year == y].sum().sort_values()
    print(y, "sum %.0f%%, without 5 best %.0f%%, coins that made money %.2f, best" % (z.sum() * 100, z.iloc[:-5].sum() * 100, (z[z != 0] > 0).mean()), (z.tail(3) * 100).round(1).to_dict())
print("--- team book")
T0 = pd.read_csv(D / "team_trades.csv", parse_dates=["t"])
print(T0.nsmallest(5, "r")[["t", "coin", "r"]].round(2).to_string(index=False))
E = pd.read_csv(D / "team_trades.csv", parse_dates=["t"])[["t", "coin", "side"]]
E["t"] = (E.t - pd.Timedelta("11min")).astype("datetime64[ns]")
o, f, q = (x[x.index >= "2022-10-01"] for x in (v3.o, v3.f, v3.q))
S = Sim(o, f, q, 2e6)
L = []
for nm, kw in {"7 days": {}, "14 days": dict(hold=84), "14 days, stop 20%": dict(hold=84, stop=.2), "14 days, stop 35%": dict(hold=84, stop=.35), "14 days, stop 50%": dict(hold=84, stop=.5),
               "14 days, sized by risk": dict(hold=84, risk=.05), "7+14 days": None}.items():
    if kw is None:
        d = (S.run(E, 42) + S.run(E, 84)) / 2
    else:
        d = S.run(E, kw.pop("hold", 42), **kw)
    d = d[d.index >= "2022-12-01"]
    L.append(dict(name=nm, **st(d)))
    print(f"{nm:26s}", st(d), yr(d))
log("team_stops", L)
print("--- both")
a = pd.read_csv(H / "returns_big_money_lean.csv", index_col=0, parse_dates=True).ret
b = pd.read_csv(H / "returns_team_fund_exit.csv", index_col=0, parse_dates=True).ret
z = pd.concat([a, b], axis=1, join="inner")
print("correlation", round(z.corr().iloc[0, 1], 2), "| half each", st(z.mean(axis=1)), yr(z.mean(axis=1)), "| both at full size (uses gross 1.2)", st(z.sum(axis=1)), yr(z.sum(axis=1)))

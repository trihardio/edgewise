"""Three-venue lean: rolling chain, coin concentration, liquidity, momentum and funding, leverage, months. Reads the pieces of o3_venues.py again."""
import json
import re

import numpy as np
import pandas as pd

import o3_venues as v3
from ev import D, H
from o2lib import average, rk
from stats import ex_best, log, st, yr

P, R, mem, F, C, W = v3.P, v3.R, v3.mem, v3.F, v3.C, v3.W
s = lambda x: x[(x.index >= "2023-11-01") & (x.index < "2026-12-23")]
print("STEP4")
_, V, _ = average(C, R, each=True)
_, V2, _ = average(C, R, .003, each=True)
turn = V - V2  # the cost of one more round of fees
V = pd.concat([V, (-(V + turn) - turn).add_suffix("|fade")], axis=1)  # the other side pays the same costs
V2 = pd.concat([V2, (V[[c for c in V if c.endswith("|fade")]] - turn.add_suffix("|fade"))], axis=1)
V, V2 = s(V), s(V2)
log("venue_chain", [dict(name=k, **st(V[k])) for k in V])
for k in (1, 5, 20, 50):
    r, r2 = [], []
    for z in pd.date_range("2024-07-01", "2026-07-01", freq="6MS"):
        p = V[V.index < z]
        b = (p.mean() / p.std()).nlargest(k).index
        i = (V.index >= z) & (V.index < z + pd.DateOffset(months=6))
        r.append(V.loc[i, b].mean(axis=1))
        r2.append(V2.loc[i, b].mean(axis=1))
    r, r2 = pd.concat(r), pd.concat(r2)
    print(f"rolling best {k} of {V.shape[1]}", st(r), yr(r), "weekly t", v3.tt(r), "| 2x", st(r2), "| no best year", ex_best(r))
    if k == 20:
        r.rename("ret").rename_axis("date").to_csv(H / "returns_big_money_lean.csv")
w = pd.DataFrame(W, P.index, P.columns)
g = s(w * R)
c = g.sum().sort_values()
print("coins", int((c != 0).sum()), "a year before costs %.1f%%, without the 10 best %.1f%%, without the 10 worst %.1f%%" % (c.sum() / len(g) * 36500, c.iloc[:-10].sum() / len(g) * 36500, c.iloc[10:].sum() / len(g) * 36500))
print("best", (c.tail(6) * 100).round(1).to_dict(), "worst", (c.head(5) * 100).round(1).to_dict())
x = s((w.clip(lower=0) * R).sum(axis=1)), s((w.clip(upper=0) * R).sum(axis=1))
mk = s(R.where(mem).mean(axis=1))
net = s(v3.c)
b = np.linalg.lstsq(np.c_[np.ones(len(net)), s(R["BTC"]), mk], net, rcond=None)[0]
print("legs a year: long %.0f%%, short %.0f%%, coin market %.0f%% | beta BTC %.2f, alts %.2f" % (x[0].mean() * 36500, x[1].mean() * 36500, mk.mean() * 36500, b[1], b[2]), "| gross", round(s(w.abs().sum(axis=1)).mean(), 2), "turnover a day", round(s(w.diff().abs().sum(axis=1)).mean(), 3), "| biggest weight", round(float(s(w).abs().max().max()), 3), "coins held", round(s((w.abs() > .001).sum(axis=1)).mean()))
fund = R - ((P.shift(-1) / P - 1).clip(-.9, 3)).fillna(0)
print("funding part %.1f%% a year" % (s((w * fund).sum(axis=1)).mean() * 36500))
vol = v3.q.groupby(v3.q.index.normalize()).sum().rolling(30, min_periods=10).mean().shift(1).reindex(P.index)
rank = vol.where(mem).rank(axis=1, ascending=False)
for nm, k in (("30 most traded", rank <= 30), ("31 to 60", (rank > 30) & (rank <= 60)), ("61 to 100", rank > 60)):
    m = s(average({"both1": C["both1"].where(k), "lean3": C["lean3"].where(k)}, R))
    print("  ", nm, st(m), yr(m))
# is it momentum, reversal, funding or wildness in disguise? take them out of the ranks each day
sd = np.log(P / P.shift(1)).rolling(30, min_periods=10).std().shift(1)
M = [rk((P / P.shift(n) - 1).where(mem)) for n in (3, 7, 28)] + [rk(fund.rolling(7).sum().shift(1).where(mem)), rk(sd.where(mem)), rk(vol.where(mem))]
Z = np.stack([m.to_numpy() for m in M], 2)
res = {}
for k in ("both1", "lean3", "size3"):
    Y = C[k].to_numpy()
    out = np.full_like(Y, np.nan)
    for i in range(len(Y)):
        q = np.isfinite(Y[i]) & np.isfinite(Z[i]).all(1)
        if q.sum() >= 30:
            A = np.c_[np.ones(q.sum()), Z[i][q]]
            out[i, q] = Y[i][q] - A @ np.linalg.lstsq(A, Y[i][q], rcond=None)[0]
    res[k] = pd.DataFrame(out, P.index, P.columns)
m = s(average(res, R))
print("after taking out momentum (3, 7, 28 days), funding, wildness, volume:", st(m), yr(m), "| same three facts as they are:", st(s(average({k: C[k] for k in res}, R))))
rng = np.random.default_rng(0)
z = net.to_numpy()
for lev in (1, 2, 3):
    half = [(np.cumprod(1 + lev * z[(rng.integers(0, len(z) - 10, 37)[:, None] + np.arange(10)).ravel()[:365]])).min() < .5 for _ in range(2000)]
    print(lev, "x", st(net * lev), "chance of losing half in a year %.3f" % np.mean(half))
print("months up", round(((1 + net).resample("ME").prod() > 1).mean(), 2), "weeks", len(net) // 7, "| November %.1f%% December %.1f%%" % tuple(((1 + net[k]).prod() - 1) * 100 for k in ("2026-11", "2026-12")))

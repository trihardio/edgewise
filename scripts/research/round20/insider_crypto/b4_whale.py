"""Whale lean, step 4: what it is made of. Average of all follow forms (nothing chosen but the side). Beta, legs, liquidity, later fills, coins, months, luck."""
import numpy as np
import pandas as pd

from b3_whale import FACT, P, R, mask, pay, sh, sleeves, weights
import b1_whale as b1
from ev import D
from stats import log, st, yr

RUN = [(k, c, b, h) for k in ("lean1", "lean3", "size1", "size3", "both1", "both3") for c in (.1, .2, .3) for b in (.1,) for h in (1, 3)]
W = sum(sleeves(weights(FACT[k], c, b), h) for k, c, b, h in RUN) / len(RUN)
s = lambda x: x[(x.index >= "2022-12-01") & (x.index < "2026-12-23")]
r = s(pay(W))
print("mix of", len(RUN), st(r), yr(r), "| 2x", st(s(pay(W, .003))), "| 3x", st(s(pay(W, .0045)))["cagr"], "| gross", round(s(pd.Series(np.abs(W).sum(1), P.index)).mean(), 2), "turnover a day", round(np.abs(np.diff(W, axis=0)).sum(1)[1100:].mean(), 3))
r.rename("ret").rename_axis("date").to_csv(D / "whale_mix.csv")
W1 = np.vstack([np.zeros((1, W.shape[1])), W[:-1]])
print("one day late", st(s(pay(W1))))
# filled 4 hours later: the 04:00 open instead of the 00:00 open
o4 = b1.o[b1.o.index.hour == 4]
o4.index = o4.index.normalize()
o4 = o4.reindex(P.index).reindex(columns=[b1.nm.get(c, c) for c in P.columns] if False else [__import__("re").sub(r"^1(?:000)+", "", c[:-4]) for c in P.columns]).set_axis(P.columns, axis=1)
R4 = ((o4.shift(-1) / o4 - 1).clip(-.9, 3)).fillna(0) + (R - ((P.shift(-1) / P - 1).clip(-.9, 3)).fillna(0))
p4 = s(pd.Series((W * R4.to_numpy()).sum(1) - np.abs(np.diff(W, axis=0, prepend=0)).sum(1) * .0015, P.index))
print("filled at 04:00", st(p4))
M = sh(mask) == True
mk = s(R.where(M).mean(axis=1))
btc = s(R["BTCUSDT"])
X = np.c_[np.ones(len(r)), btc, mk - btc]
b = np.linalg.lstsq(X, r, rcond=None)[0]
e = r - X @ b
print("beta BTC %.2f alts %.2f, left over %.1f%% a year, t %.1f" % (b[1], b[2], b[0] * 36500, b[0] / (e.std() / len(r) ** .5)), "| weekly t %.1f" % (lambda w: w.mean() / w.std() * len(w) ** .5)((1 + r).resample("W").prod() - 1))
Wd = pd.DataFrame(W, P.index, P.columns)
pn = s(Wd * R)
L, S = s((Wd.clip(lower=0) * R).sum(axis=1)) - s(Wd.clip(lower=0).sum(axis=1)) * mk, s((Wd.clip(upper=0) * R).sum(axis=1)) - s(Wd.clip(upper=0).sum(axis=1)) * mk
print("before costs, over the coin market: long leg %.1f%% short leg %.1f%% a year" % (L.mean() * 36500, S.mean() * 36500))
c = pn.sum().sort_values()
print("coins", int((c != 0).sum()), "best", (c.tail(5) * 100).round(1).to_dict(), "worst", (c.head(4) * 100).round(1).to_dict(), "| without the 10 best coins %.1f%% a year before costs, with %.1f%%" % (c.iloc[:-10].sum() / len(pn) * 36500, c.sum() / len(pn) * 36500))
q = (1 + r).resample("QE").prod() - 1
print("quarters", {str(k.date())[2:7]: round(v * 100, 1) for k, v in q.items()}, "| months up", round(((1 + r).resample("ME").prod() > 1).mean(), 2))
v = b1.q.groupby(b1.q.index.normalize()).sum().rolling(30, min_periods=10).mean().shift(1).reindex(P.index).reindex(columns=[__import__("re").sub(r"^1(?:000)+", "", x[:-4]) for x in P.columns]).set_axis(P.columns, axis=1).where(M)
rk = v.rank(axis=1, ascending=False)
f = FACT["both1"]
for nm, k in (("50 largest", rk <= 50), ("rank 51-100", rk > 50)):
    x = f.where(k)
    print(nm, st(s(pay(sleeves(weights(x, .2, .1), 3)))), yr(s(pay(sleeves(weights(x, .2, .1), 3)))))
rng = np.random.default_rng(0)
n = []
for _ in range(100):  # luck: each coin keeps another coin's whole history of ranks
    p = rng.permutation(f.shape[1])
    x = pd.DataFrame(f.to_numpy()[:, p], f.index, f.columns).where(M)
    n.append(st(s(pay(sleeves(weights(x, .2, .1), 3), 0)))["sh"])
g = st(s(pay(sleeves(weights(f, .2, .1), 3), 0)))["sh"]
print("before costs Sharpe %.2f; coin names shuffled: mean %.2f sd %.2f, share as good %.2f" % (g, np.mean(n), np.std(n), np.mean(np.array(n) >= g)))
# funding is part of it?
fd = (R - ((P.shift(-1) / P - 1).clip(-.9, 3)).fillna(0))
print("of which funding %.1f%% a year" % (s((Wd * fd).sum(axis=1)).mean() * 36500))
log("whale_mix", [dict(name="mix36", **st(r))])

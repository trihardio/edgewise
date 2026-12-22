"""Rolling chain, all rules and leverage levels, with and without the volatility target, 1x and 2x costs."""
import pandas as pd, numpy as np, warnings
from lib import *
R, R2 = load(), load(2); rows, WS = [], {}
for rule in "MEQ":
    for L in (1, 1.5, 2, 3, 4, 5):
        W = {y: january(R, y, rule, L) for y in range(2022, 2027)}; WS[rule, L] = W
        for vt in (False, True):
            x = chain(R, W, vt); s = stat(x); m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1; y = (1 + x).groupby(x.index.year).prod() - 1
            r = dict(rule=rule, L=L, vt=vt, units=np.mean([w.sum() for w in W.values()]), **s, worst_m=100 * m.min(), x2=stat(chain(R2, W, vt))["yr"], exbest=100 * ((1 + y).drop(y.idxmax()).prod() ** (365 / (x.index.year != y.idxmax()).sum()) - 1), **{f"y{k}": 100 * v for k, v in y.items()}); rows.append(r)
            if rule == "M": x.rename("ret").rename_axis("date").to_csv(H / f"data/chain_{rule}_{L}_{int(vt)}.csv")
T = pd.DataFrame(rows); T.round(2).to_csv(H / "trials.csv", index=False); pd.options.display.width = 220
print(T.round(1).assign(sr=T.sr.round(2)).to_string(index=False))
for L in (1, 2, 3): print(L, "\n", (100 * pd.DataFrame(WS["M", L])).round(0).astype(int).loc[lambda d: d.sum(axis=1) > 0].to_string()); print(pd.DataFrame({y: money(w) for y, w in WS["M", L].items()}).round(2).to_string())

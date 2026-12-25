"""1. How often to even out, and bands. Same paths for every rule; crypto size 2x and the crypto size that lands on a 35% bad case."""
import sys, time, numpy as np, pandas as pd
from sim import *
S = [int(a) for a in sys.argv[1:]] or [1]; F = (1.5, 2., 2.5)
RULES = {"paid monthly inside, yearly over all (round 22's plan)": {}, "free: inside daily, yearly over all (round 22's simulator)": dict(inside=1, fees=0), "never": dict(inside=0, across=0), "yearly all": dict(inside=0, across=365), "half-yearly all": dict(inside=0, across=182), "quarterly all": dict(inside=0, across=91),
         "monthly all": dict(inside=0, across=30), "weekly all": dict(inside=0, across=7), "daily all": dict(inside=0, across=1), "monthly inside, quarterly all": dict(inside=30, across=91), "yearly inside and all, no monthly": dict(inside=0, across=365),
         **{f"band {b:.0%}, seen weekly": dict(inside=0, across=0, band=b) for b in (.1, .2, .3, .5, .75)}, **{f"band {b:.0%}, seen monthly": dict(inside=0, across=0, band=b, check=30) for b in (.2, .3, .5)}, **{f"place band {b:.0%} weekly, inside monthly": dict(inside=30, across=0, xband=b) for b in (.1, .2, .35, .5)}}
o = []
for s in S:
    X, hit, out, _ = paths(s)
    for n, k in RULES.items():
        for f in F: W, p = run(X, W27, L(f), hit, out, **k); o.append(dict(seed=s, rule=n, f=f, **score(W), cost=100 * p.mean()))
d = pd.DataFrame(o); d.to_csv(H / f"data/r1_{'_'.join(map(str, S))}.csv", index=False)
a = d.groupby(["rule", "f"], sort=False).mean().drop(columns="seed"); eq = {n: np.interp(35, a.loc[n].bad, a.loc[n].log) for n in RULES}; z = a.xs(2., level="f"); z["log_at_35"] = pd.Series(eq); print(z[["yr", "log", "dd", "bad", "tail", "half", "cost", "log_at_35"]].round(2).to_string())

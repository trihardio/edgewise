"""8. Coin money against coin size: the same bet with less money on the exchanges. Grid of share x size, with edges as planned and halved, crashes as assumed and 1.5 times as deep. The money freed goes to the other books in their present proportions."""
import sys, numpy as np, pandas as pd
import sim
from sim import *
S = [int(a) for a in sys.argv[1:]] or [1, 2]; o = []
CASES = {"plan": (None, 1.), "all halved": ([.5] * 6, 1.), "crash 1.5x": (None, 1.5)}
for s in S:
    for c, (e, deep) in CASES.items():
        sim.DEEP = DEEP * deep; X, hit, out, _ = paths(s, 3000, edge=e)
        for sh in (.10, .15, .20, .25, .30, .35, .40):
            w = np.where(CR, W27 / .35 * sh, W27 / .649 * (1 - sh))
            for f in (1., 1.5, 2., 2.5, 3., 3.5): W, p = run(X, w, L(f), hit, out); o.append(dict(seed=s, case=c, share=sh, size=f, **score(W)))
d = pd.DataFrame(o); d.to_csv(H / "data/r8.csv", index=False)
for c in CASES:
    q = d[d.case == c].groupby(["share", "size"])[["yr", "log", "bad", "half"]].mean(); print(c); print("a year (middle)"); print(q.yr.unstack().round(1).to_string()); print("bad case"); print(q.bad.unstack().round(1).to_string())
    if c != "plan": print("chance of half"); print(q.half.unstack().round(1).to_string())

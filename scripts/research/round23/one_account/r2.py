"""2. Idle money. Interest on coin margin, part of the coin money kept in bills outside the exchange, and what each costs in a crash. Rule: monthly inside, yearly over all."""
import sys, numpy as np, pandas as pd
from sim import *
S = [int(a) for a in sys.argv[1:]] or [1, 2, 3]; F = (1.5, 2., 2.5); K = {}
for st in (0., .2, .3, .4, .5):
    for i in ((0., .0175, .035) if st in (0., .3) else (0.,)): K[(st, i)] = dict(stash=st, idle=[i, i, 0, 0, 0, 0])
o = []
for s in S:
    X, hit, out, _ = paths(s)
    for (st, i), k in K.items():
        for f in F: W, p = run(X, W27, L(f), hit, out, **k); o.append(dict(seed=s, stash=st, pays=i, f=f, **score(W)))
d = pd.DataFrame(o); d.to_csv(H / "data/r2.csv", index=False); d["at35"] = 0.
g = d.groupby(["seed", "stash", "pays"]).apply(lambda z: np.interp(35, z.bad, z.log)).unstack("seed"); a = d[d.f == 2].groupby(["stash", "pays"])[["yr", "log", "dd", "bad", "tail", "half"]].mean(); a["log_at35"] = g.mean(axis=1); a["least"], a["most"] = g.sub(g.loc[(0., 0.)]).min(axis=1), g.sub(g.loc[(0., 0.)]).max(axis=1); print(a.round(2).to_string())

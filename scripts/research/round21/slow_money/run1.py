"""Dollar account, all versions, rolling choice. Assets of long history first; bitcoin apart."""
import itertools
import time

import numpy as np
import pandas as pd
from eng import ME, SIDE, features, month_ends, roll, sim, stats, weights, years

X = pd.read_parquet(ME / "data/rets.parquet")
ST = pd.read_parquet(ME / "data/state.parquet")
A = ["SPX", "NDX", "GLD", "ITB", "LTB"]
SETS = {"SG": ["SPX", "GLD"], "SGI": ["SPX", "GLD", "ITB"], "SNGI": ["SPX", "NDX", "GLD", "ITB"], "SNG": ["SPX", "NDX", "GLD"],
        "NG": ["NDX", "GLD"], "ALL": A}
GRID = list(itertools.product(SETS, ("eq", "ivol", "stock"), (0., .5, 1.), (0., .5), ("cash", "share"), (0, .08, .10, .12, .15), (1., 1.5), (1, 3)))
GRID = [g for g in GRID if g[5] or g[6] == 1.]


def load(cost=1., lag=1, shift=0, grid=GRID):
    d = X.index
    dec = month_ends(d, "1969-09-01")
    f = features(X, A, dec, state=ST)
    if shift:
        f["trend"] = np.roll(f["trend"], shift, 0)
    W = np.stack([weights(f, A, SETS[g[0]], *g[1:]) for g in grid])
    r, t = sim(W, dec, X[A].to_numpy(), X.cash.to_numpy(), np.array([SIDE[a] for a in A]), cost, lag=lag)
    k = dec[0] + 1
    return d[k:], r[:, k:], t, W, dec


if __name__ == "__main__":
    t0 = time.time()
    d, r, t, W, dec = load()
    print(len(GRID), "versions", round(time.time() - t0), "s")
    np.save(ME / "data/r1.npy", r)
    sp, cash = X.SPX.loc[d[0]:].to_numpy(), X.cash.loc[d[0]:].to_numpy()
    g = pd.DataFrame(GRID, columns="set base floor value freed tvol cap every".split())
    S = pd.DataFrame([stats(x, cash) for x in r])
    S["turn"] = t
    pd.concat([g, S], axis=1).round(3).to_csv(ME / "trials_usd.csv", index=False)
    for c in g:
        print(pd.concat([g, S], axis=1).groupby(c)[["cagr", "vol", "sharpe", "dd", "turn"]].mean().round(2).to_string())
    for name, m in (("cap 1", g.cap == 1), ("cap 1.5", g.cap > 0)):
        i = np.flatnonzero(m)
        o, p = roll(d, r[i], sp)
        k = d.year >= 1980
        for a, b in ((1980, 2026), (1980, 2003), (2004, 2026), (2015, 2026)):
            q = (d.year >= a) & (d.year <= b)
            print(name, a, b, *(" ".join(f"{x} {v:.2f}" for x, v in stats(z[q], cash[q]).items()) for z in (o, sp)), sep=" | ")
        print(years(d[k], o[k]).to_dict())
        for y in (1980, 1990, 2000, 2010, 2020, 2026):
            print(y, len(p[y]), g.iloc[i[p[y][:3]]].astype(str).agg(" ".join, axis=1).tolist())
        pd.DataFrame({"date": d[k], "ret": o[k]}).to_csv(ME / f"data/chain1_{name.replace(' ', '')}.csv", index=False)

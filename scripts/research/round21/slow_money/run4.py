"""The committee: 64 plain mixes held side by side. Only its size is chosen, each January, by the half-the-fall rule. Dollars, rupiah and five other homes."""
import itertools
import sys

import numpy as np
import pandas as pd
import run2 as R2
from eng import ME, SIDE, features, month_ends, roll, sim, stats, years

TV, CAPS = (.06, .08, .10, .12, .14, .16, .18, .20), (1., 1.5, 2.)
SHAPES = list(itertools.product(("SG", "SNG", "SGI", "SNGI"), ("eq", "ivol"), (0., .5), ("cash", "bond"), (1, 3)))


def committee(run_one, shapes, tv=TV, caps=CAPS):
    """One daily return per size: the average weight of all shapes, so their opposite trades cancel."""
    return {(t, c): run_one(shapes, t, c) for t in tv for c in caps}


def usd(X, br, btc=0., cost=1., shift=0, spread=.015, shapes=SHAPES, tv=TV, caps=CAPS, floor=None, lag=1, perm=None):
    dec = month_ends(X.index, "1969-09-01")
    f = R2.feats(dec=dec, br=br)
    if shift:
        f["trend"] = np.roll(f["trend"], shift, 0)
    if floor is not None:
        f["trend"] = np.ones_like(f["trend"]) * floor
    W = []
    for t in tv:
        for c in caps:
            S = np.stack([R2.weights2(f, R2.SETS[s], b, "t", v, 0., idle, t, c, 1, btc=btc) for s, b, v, idle, ev in shapes if ev == 1])
            Q = S.copy()                              # the quarterly half of the committee: weights of the last quarter's decision
            k = np.arange(S.shape[1]) // 3 * 3
            W.append((S.mean(0) + Q[:, k].mean(0)) / 2)
    W = np.stack(W)
    r, tn = sim(W, dec, X[R2.A].to_numpy(), X.cash.to_numpy(), np.array([SIDE[a] for a in R2.A]), cost, spread=spread, lag=lag)
    i = dec[0] + 1
    return X.index[i:], r[:, i:], tn, W, dec


def pick_size(d, r, sp, first=1980, frac=.5):
    return roll(d, r, sp, first=first, top=1e-9, frac=frac)


def line(name, o, cash):
    s = stats(o, cash)
    return f"{name:28s} {s['cagr']:6.2f} vol {s['vol']:5.1f} sh {s['sharpe']:5.2f} fall {s['dd']:5.1f}"


SPANS = ((1980, 2026), (1980, 2003), (2004, 2026), (2015, 2026))
if __name__ == "__main__":
    X, br = R2.X, pd.read_parquet(ME / "data/breadth.parquet").b
    keys = [(t, c) for t in TV for c in CAPS]
    sp, cash = X.SPX.to_numpy(), X.cash.to_numpy()
    rows = []
    for name, kw in (("base", {}), ("btc5", {"btc": .05}), ("btc10", {"btc": .10}), ("2x costs", {"cost": 2.}), ("financing +0.5%", {"spread": .005}),
                     ("no dial (always in)", {"floor": 1.}), ("a week late", {"lag": 5})):
        d, r, tn, W, dec = usd(X, br, **kw)
        s, c = sp[-len(d):], cash[-len(d):]
        for cap in CAPS:
            i = [j for j, k in enumerate(keys) if k[1] <= cap]
            o, p = pick_size(d, r[i], s)
            print(f"{name:20s} cap {cap}", *(line("", o[q], c[q]).strip() for a, b in SPANS for q in [(d.year >= a) & (d.year <= b)]), sep=" | ")
            if cap != 1.5:
                pd.DataFrame({"date": d, "ret": o})[d.year >= 1980].to_csv(ME / f"data/c4_{name.split(' ')[0]}_{cap}.csv", index=False)
            if name == "base":
                print("   sizes", {y: keys[i[p[y][0]]] for y in (1980, 1988, 1990, 2000, 2009, 2010, 2020, 2026)}, "turnover", np.round(tn[i][[0, -1]], 2))
                print("   years", years(d[d.year >= 1980], o[d.year >= 1980]).to_dict())
        if name == "base":
            print("S&P 500".ljust(28), *(line("", s[q], c[q]).strip() for a, b in SPANS for q in [(d.year >= a) & (d.year <= b)]), sep=" | ")
            sixty = .6 * s + .4 * X.ITB.to_numpy()[-len(d):]
            print("60/40 daily".ljust(28), *(line("", sixty[q], c[q]).strip() for a, b in SPANS for q in [(d.year >= a) & (d.year <= b)]), sep=" | ")
            print("each size, 1980 on"); q = d.year >= 1980
            for j, k in enumerate(keys):
                if k[0] in (.08, .12, .16, .20):
                    print("  ", k, line("", r[j][q], c[q]).strip())

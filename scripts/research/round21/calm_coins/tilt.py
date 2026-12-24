"""Softer than a veto: lean the three books toward calm longs and wild shorts, k times the rank, sides kept at their size. Control: 40 random ranks."""
import filt_lib as fl
import numpy as np
import pandas as pd

F, P = fl.F, fl.P
g = lambda z: z.mean() / z.std() * 365**.5  # noqa: E731


def side(x, m):
    y = x * m
    return y.mul((x.sum(axis=1) / y.sum(axis=1).where(y.sum(axis=1) > 0)).fillna(0), axis=0)


def tilt(T, rk, kl, ks):
    m = lambda k: (1 + k * (rk.fillna(.5) - .5) * 2).clip(lower=0)  # noqa: E731
    return side(T.clip(lower=0), m(-kl)) - side(-T.clip(upper=0), m(ks))


for bk, T, pnl, idx, cols, st in fl.books():
    base = pnl(T); base = base[base.index >= st]
    F.line(bk, base, start=st)
    W = fl.wild("vol90", T, idx, cols)
    print("   coins with a wildness", round(W.where(T != 0).notna().sum(axis=1).mean(), 1), "of", round((T != 0).sum(axis=1).mean(), 1))
    for kl, ks in ((.5, .5), (1, 1), (1, 0), (0, 1), (0, -1), (-1, 0), (-1, -1)):
        x = pnl(tilt(T, W.where(T != 0).rank(axis=1, pct=True), kl, ks)); x = x[x.index >= st]
        d = x * base.std() / x.std() - base
        nul = []
        for j in range(40):
            u = pd.DataFrame(np.random.default_rng(j).random((len(idx) // 90 + 1, len(cols)))).loc[np.arange(len(idx)) // 90].set_axis(idx).set_axis(T.columns, axis=1)
            y = pnl(tilt(T, u.where(T != 0).rank(axis=1, pct=True), kl, ks)); nul.append(g(y[y.index >= st]))
        print(f"  calm longs {kl:+} wild shorts {ks:+}: sharpe {g(x):.2f} against {g(base):.2f}, gain {d.mean() * 36500:+.1f}% a year t {d.mean() / d.std() * len(d)**.5:.1f}",
              (d.groupby(d.index.year).sum() * 100).round().astype(int).to_dict(), f"beats {np.mean([g(x) > n for n in nul]):.0%} of random", flush=True)
if True:   # Winner Picker's hedge: which of the 100 most traded coins to short
    U = P.uni(100)
    Z = pd.read_parquet(fl.R / "round19/ml_crypto/data/T_pick.parquet").astype(float).reindex(index=P.idx, columns=P.cols).fillna(0)
    for s in ("vol30", "vol90"):
        rk = fl.sig[s].where(U).rank(axis=1, pct=True)
        for a, b in ((0, 1), (.2, 1), (.4, 1), (.6, 1), (.8, 1), (0, .8), (0, .4)):
            M = (U & ~((rk <= a) | (rk > b))).astype(float) if a or b < 1 else U.astype(float)
            F.line(f"picker hedge {s} ranks {a}-{b}", F.pnl(P, (Z - M.div(M.sum(axis=1), axis=0)).fillna(0) / 2), start="2022-01-01")

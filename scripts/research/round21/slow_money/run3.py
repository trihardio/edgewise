"""The rupiah account: Indonesian dividend stocks or the index, S&P 500, Nasdaq and gold in rupiah, bitcoin apart, rupiah bills."""
import itertools

import numpy as np
import pandas as pd
import run2 as R2
from eng import ME, features, month_ends, roll, sim, stats, years

RS = ME.parents[1]
FX_SIDE = .0025
SIDEI = {"DIV": .0050, "JKR": .0040, "SPX": FX_SIDE, "NDX": FX_SIDE, "GLD": FX_SIDE, "BTC": .0035}
A = list(SIDEI)
SETS = {"DG": "DIV GLD", "JG": "JKR GLD", "SG": "SPX GLD", "DSG": "DIV SPX GLD", "JSG": "JKR SPX GLD", "SNG": "SPX NDX GLD", "DSNG": "DIV SPX NDX GLD", "DNG": "DIV NDX GLD"}
SETS = {k: v.split() for k, v in SETS.items()}
GRID = list(itertools.product(SETS, ("eq", "ivol"), ("t", "tb"), (0., .5), (0., 1.), (.08, .10, .12, .15, .20), (1., 1.5), (1, 3)))


def panel():
    X = pd.read_parquet(ME / "data/rets.parquet")
    d = X.index
    on = pd.read_csv(RS / "round19/idx52w/data/IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]
    on = pd.Series(on.values, on.index + pd.offsets.MonthEnd(0))                 # a month's average, used from the month's end
    bi = pd.read_parquet(RS / "round20/macro_new/data/bis_pol.parquet", columns=["ID"]).ID.dropna()
    c = pd.concat([on[on.index < bi.index[0]], bi])
    c = c.reindex(c.index.union(d)).ffill().reindex(d).shift(1)
    P = pd.DataFrame(index=d)
    P["cash"] = (c - .75).clip(lower=0) / 100 / 252                              # what a bank gets on idle money at Bank Indonesia
    for a in ("SPX", "NDX", "GLD", "BTC"):
        P[a] = (1 + X[a]) * (1 + X.IDR) - 1
    P["JKR"] = X.JK + (.02 - .006) / 252
    b = pd.read_parquet(ME / "data/idx_books.parquet")
    b = b[[f"{r}|{l}|{n}|3" for r in ("yield", "steady") for l, n in ((100, 20), (60, 15), (150, 30))]].fillna(0)
    e = (1 + b).cumprod().mean(axis=1)                                          # six baskets side by side: no single one was picked
    P["DIV"] = e.reindex(e.index.union(d)).ffill().reindex(d).pct_change(fill_method=None)
    P["IDR"] = X.IDR
    return P


def feats(P, dec, br, btc_from="2018-01-01"):
    ST = pd.read_parquet(ME / "data/state.parquet")
    f = features(P, A, dec, state=ST)
    f["ok"][:, A.index("BTC")] &= P.index[dec] >= btc_from
    f["breadth"] = br.reindex(P.index).ffill().iloc[dec].fillna(.5).to_numpy()
    return f


def run(grid, P, btc=0., cost=1., start="2000-01-01", br=None, **k):
    dec = month_ends(P.index, start)
    f = feats(P, dec, br)
    W = np.stack([R2.weights2(f, SETS[g[0]], g[1], g[2], g[3], g[4], "cash", *g[5:], btc=btc, A=A) for g in grid])
    r, t = sim(W, dec, P[A].to_numpy(), P.cash.to_numpy(), np.array([SIDEI[a] for a in A]), cost, spread=.03, **k)
    i = dec[0] + 1
    return P.index[i:], r[:, i:], t, W


if __name__ == "__main__":
    P = panel()
    br = pd.read_parquet(ME / "data/breadth.parquet").b
    y = P.groupby(P.index.year)
    print((y.apply(lambda q: (1 + q.fillna(0)).prod() - 1) * 100).round(1).loc[1996:].to_string())
    g = pd.DataFrame(GRID, columns="set base dial value tilt tvol cap every".split())
    for btc in (0., .05):
        d, r, t, W = run(GRID, P, btc, br=br)
        q = d.year >= 2004
        cash, sp = P.cash.loc[d[0]:].to_numpy(), P.SPX.loc[d[0]:].to_numpy()
        S = pd.DataFrame([stats(x[q], cash[q]) for x in r])
        S["turn"] = t
        pd.concat([g, S], axis=1).round(3).to_csv(ME / f"trials_idr_btc{btc}.csv", index=False)
        if not btc:
            for c in g:
                print(pd.concat([g, S], axis=1).groupby(c)[["cagr", "vol", "sharpe", "dd", "turn"]].mean().round(2).to_string(header=c == "set"))
        for cap in (1., 1.5):
            i = np.flatnonzero(g.cap <= cap)
            o, p = roll(d, r[i], sp, first=2006)
            for a, b in ((2006, 2026), (2006, 2015), (2016, 2026)):
                k = (d.year >= a) & (d.year <= b)
                print(btc, cap, a, b, *(n + " " + " ".join(f"{x} {v:.2f}" for x, v in stats(z[k], cash[k]).items()) for n, z in
                      (("chain", o), ("SPX", sp), ("IHSG", P.JKR.loc[d[0]:].to_numpy()), ("DIV", P.DIV.loc[d[0]:].fillna(0).to_numpy()), ("bills", cash))), sep=" | ")
            print(years(d[d.year >= 2006], o[d.year >= 2006]).to_dict())
            print([" ".join(map(str, g.iloc[i[p[u][0]]])) for u in (2006, 2010, 2015, 2020, 2026)])
            pd.DataFrame({"date": d, "ret": o})[d.year >= 2006].to_csv(ME / f"data/chain3_b{btc}_c{cap}.csv", index=False)

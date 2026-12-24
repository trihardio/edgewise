"""Luck checks and the fresh test of the committee. The size is frozen at 20% volatility with at most 1x, what the rolling choice took every year in dollars."""
import itertools
import sys

import numpy as np
import pandas as pd
import run2 as R2
import run3 as R3
import run4 as R4
from eng import ME, features, month_ends, sim, stats, years

Y = ME.parents[1] / "round20/idx_regime/data/y"
MAC = ME.parents[1] / "round20/macro_new/data"
HOMES = {"Japan": ("EWJ", "JP"), "Hong Kong": ("EWH", "HK"), "Malaysia": ("EWM", "MY"), "Korea": ("EWY", "KR"), "Brazil": ("EWZ", "BR"),
         "South Africa": ("EZA", "ZA"), "Turkey": ("TUR", "TR"), "Thailand": ("THD", "TH"), "India": ("_BSESN", "IN")}


def weights_mean(f, A, sets, tv, cap, vals=(0., .5), every=(1, 3), bases=("eq", "ivol"), btc=0.):
    R2.SETS.update(sets)
    S = np.stack([R2.weights2(f, u, b, "t", v, 0., "cash", tv, cap, 1, btc=btc, A=A) for u in sets.values() for b in bases for v in vals])
    k = np.arange(S.shape[1]) // 3 * 3
    return (S.mean(0) * (1 in every) + S[:, k].mean(0) * (3 in every)) / len(every)


def account(P, A, side, sets, start, tv=(.20,), caps=(1.,), cost=1., spread=.03, br=None, shift=0, dial=None, btc=0., lag=1):
    dec = month_ends(P.index, start)
    f = features(P, A, dec, state=pd.read_parquet(ME / "data/state.parquet"))
    f["breadth"] = np.ones(len(dec))
    if "BTC" in A:
        f["ok"][:, A.index("BTC")] &= P.index[dec] >= "2018-01-01"
    if shift:
        f["trend"] = np.roll(f["trend"], shift, 0)
    if dial == "one":
        f["trend"] = np.ones_like(f["trend"])
    if dial == "mean":
        f["trend"] = pd.DataFrame(f["trend"]).expanding().mean().to_numpy()
    W = np.stack([weights_mean(f, A, sets, t, c, btc=btc) for t in tv for c in caps])
    r, tn = sim(W, dec, P[A].to_numpy(), P.cash.to_numpy(), np.array([side[a] for a in A]), cost, spread=spread, lag=lag)
    i = dec[0] + 1
    return P.index[i:], r[:, i:], tn, W, dec


def home(etf, cc):
    X = R2.X
    d = X.index
    e = pd.read_parquet(Y / f"{etf}.parquet")
    e.index = pd.DatetimeIndex(e.index).tz_localize(None).normalize()
    e = e["Adj Close"][~e.index.duplicated()].dropna()
    fx = pd.read_parquet(MAC / "bis_xru.parquet", columns=[cc])[cc].dropna()
    fx = fx.reindex(fx.index.union(d)).ffill().reindex(d)
    pol = pd.read_parquet(MAC / "bis_pol.parquet", columns=[cc])[cc].dropna()
    pol = pol.reindex(pol.index.union(d)).ffill().reindex(d).shift(1)
    q = fx.pct_change()
    P = pd.DataFrame({a: (1 + X[a]) * (1 + q) - 1 for a in ("SPX", "NDX", "GLD")})
    er = e.reindex(e.index.union(d)).ffill().reindex(d).pct_change()
    P["HOME"] = er if etf.startswith("_") else (1 + er) * (1 + q) - 1
    P["cash"] = (pol - .5).clip(lower=0) / 100 / 252
    return P.loc[max(e.index[0], pol.first_valid_index()):]


def show(n, o, c, w=26):
    return R4.line(n, o, c)


if __name__ == "__main__":
    X, br = R2.X, pd.read_parquet(ME / "data/breadth.parquet").b
    fixed = dict(tv=(.20,), caps=(1.,))
    d, r, *_ = R4.usd(X, br, **fixed)
    q = d.year >= 1980
    c, s = X.cash.to_numpy()[-len(d):][q], X.SPX.to_numpy()[-len(d):][q]
    base = r[0][q]
    print(show("committee 20% 1x", base, c)); print(show("S&P", s, c))
    for n, sh in (("without Nasdaq", ("SG", "SGI")), ("without bonds", ("SG", "SNG"))):
        z = R4.usd(X, br, shapes=[g for g in R4.SHAPES if g[0] in sh], **fixed)[1][0][q]
        print(show(n, z, c))
    R2.SETS.update({"S": ["SPX"], "G": ["GLD"], "SI": ["SPX", "ITB"], "SNI": ["SPX", "NDX", "ITB"]})
    for n, sh in (("without gold", ("SI", "SNI")), ("only S&P by trend", ("S",)), ("only gold by trend", ("G",))):
        z = R4.usd(X, br, shapes=list(itertools.product(sh, ("eq",), (0.,), ("cash",), (1, 3))), **fixed)[1][0][q]
        print(show(n, z, c))
    # luck: the same dial at the wrong time
    dec_n = len(month_ends(X.index, "1969-09-01"))
    sh = np.random.default_rng(1).choice(np.arange(24, dec_n - 24), 150, replace=False)
    z = [stats(R4.usd(X, br, shift=int(k), shapes=[g for g in R4.SHAPES if g[4] == 1], **fixed)[1][0][q], c) for k in sh]
    b1 = stats(R4.usd(X, br, shapes=[g for g in R4.SHAPES if g[4] == 1], **fixed)[1][0][q], c)
    z = pd.DataFrame(z)
    print("dial moved in time, 150 shifts, 5/50/95%:", z.quantile([.05, .5, .95]).round(2).to_dict("list"), "real", {k: round(v, 2) for k, v in b1.items()},
          "share of shifts better on return / Sharpe / fall", (z.cagr > b1["cagr"]).mean().round(3), (z.sharpe > b1["sharpe"]).mean().round(3), (z.dd < b1["dd"]).mean().round(3))
    # rupiah
    P = R3.panel()
    A = ["DIV", "SPX", "NDX", "GLD", "BTC"]
    sets = {"a": ["DIV", "GLD"], "b": ["DIV", "SPX", "GLD"], "c": ["DIV", "SPX", "NDX", "GLD"], "d": ["SPX", "NDX", "GLD"]}
    P5 = P.loc["2000-01-01":]
    print("RUPIAH, 2006 on; years need three years of the dividend basket")
    for n, kw in (("committee", {}), ("2x costs", {"cost": 2.}), ("a week late", {"lag": 5}), ("no dial", {"dial": "one"}), ("dial = its past average", {"dial": "mean"}),
                  ("5% bitcoin", {"btc": .05}), ("10% bitcoin", {"btc": .10})):
        d, r, tn, W, dec = account(P5, A, R3.SIDEI, sets, "2003-12-01", **kw)
        k = d.year >= 2006
        cc = P5.cash.to_numpy()[-len(d):]
        print(show(n, r[0][k], cc[k]), "| 06-15", show("", r[0][k & (d.year < 2016)], cc[k & (d.year < 2016)]).strip(), "| 16-26", show("", r[0][d.year >= 2016], cc[d.year >= 2016]).strip(), "turn", tn.round(1))
        pd.DataFrame({"date": d[k], "ret": r[0][k]}).to_csv(ME / f"data/idr_{n.replace(' ', '').replace('%', '')}.csv", index=False)
        if n == "committee":
            print("   ", years(d[k], r[0][k]).to_dict())
            for a in ("SPX", "GLD", "DIV", "JKR"):
                v = P5[a].fillna(0).to_numpy()[-len(d):][k]
                print("  ", show(a, v, cc[k]), {y: x for y, x in years(d[k], v).items() if y in (2008, 2013, 2015, 2018, 2020, 2022)})
            z = [stats(account(P5, A, R3.SIDEI, sets, "2003-12-01", shift=int(j))[1][0][k], cc[k]) for j in range(12, len(dec) - 12, 2)]
            b1, z = stats(r[0][k], cc[k]), pd.DataFrame(z)
            print("    shifts", len(z), z.quantile([.05, .5, .95]).round(2).to_dict("list"), "better on return/Sharpe/fall", [(z.cagr > b1["cagr"]).mean().round(3), (z.sharpe > b1["sharpe"]).mean().round(3), (z.dd < b1["dd"]).mean().round(3)])
    print("OTHER HOMES, frozen")
    sets = {"a": ["HOME", "GLD"], "b": ["HOME", "SPX", "GLD"], "c": ["HOME", "SPX", "NDX", "GLD"], "d": ["SPX", "NDX", "GLD"]}
    side = {"HOME": .001, "SPX": .0025, "NDX": .0025, "GLD": .0025}
    for n, (etf, cc) in HOMES.items():
        P = home(etf, cc)
        st = P.index[0] + pd.DateOffset(months=14)
        d, r, tn, *_ = account(P, list(side), side, sets, st)
        r0 = account(P, list(side), side, sets, st, dial="one")[1][0]
        cc = P.cash.to_numpy()[-len(d):]
        print(n.ljust(13), str(d[0])[:7], "|", show("", r[0], cc).strip(), "| no dial", show("", r0, cc).strip(), "| S&P", show("", P.SPX.to_numpy()[-len(d):], cc).strip(), "| home", show("", P.HOME.fillna(0).to_numpy()[-len(d):], cc).strip())

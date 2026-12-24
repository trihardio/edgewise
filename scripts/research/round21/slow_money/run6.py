"""Final proof: each January the half-the-fall rule picks dial (full, half, off) and size for the committee. Dollars and rupiah. Writes the return files."""
import itertools

import numpy as np
import pandas as pd
import run2 as R2
import run3 as R3
import run4 as R4
from eng import ME, SIDE, features, month_ends, roll, sim, stats, years
from run5 import weights_mean

FLOORS, TV = (0., .5, 1.), (.08, .10, .12, .14, .16, .18, .20)
USD_SETS = {k: v.split() for k, v in {"SG": "SPX GLD", "SNG": "SPX NDX GLD", "SGI": "SPX GLD ITB", "SNGI": "SPX NDX GLD ITB"}.items()}
IDR_SETS = {k: v.split() for k, v in {"a": "DIV GLD", "b": "DIV SPX GLD", "c": "DIV SPX NDX GLD", "d": "SPX NDX GLD"}.items()}
UA, IA = ["SPX", "NDX", "GLD", "ITB", "BTC"], ["DIV", "SPX", "NDX", "GLD", "BTC"]


def account(P, A, side, sets, start, caps, cost=1., spread=.015, btc=0., lag=1):
    dec = month_ends(P.index, start)
    f0 = features(P, A, dec, state=pd.read_parquet(ME / "data/state.parquet"))
    f0["ok"][:, A.index("BTC")] &= P.index[dec] >= "2018-01-01"
    f0["breadth"] = np.ones(len(dec))
    keys, W = [], []
    for fl, t, c in itertools.product(FLOORS, TV, caps):
        f = {**f0, "trend": fl + (1 - fl) * f0["trend"]}
        f["trend"][:, A.index("BTC")] = f0["trend"][:, A.index("BTC")]
        keys.append((fl, t, c))
        W.append(weights_mean(f, A, sets, t, c, btc=btc))
    W = np.stack(W)
    r, tn = sim(W, dec, P[A].to_numpy(), P.cash.to_numpy(), np.array([side[a] for a in A]), cost, spread=spread, lag=lag)
    i = dec[0] + 1
    return P.index[i:], r[:, i:], tn, W, dec, keys


def report(name, d, o, c, spans):
    z = [f"{a}-{b} " + R4.line("", o[q], c[q]).strip() for a, b in spans for q in [(d.year >= a) & (d.year <= b)]]
    print(name.ljust(24), *z, sep=" | ")


def chain(P, A, side, sets, start, first, spans, caps=(1.,), verbose=False, **kw):
    d, r, tn, W, dec, keys = account(P, A, side, sets, start, caps, **kw)
    s, c = P.SPX.fillna(0).to_numpy()[-len(d):], P.cash.to_numpy()[-len(d):]
    o, p = roll(d, r, s, first=first, top=1e-9)
    if verbose:
        print("   picks (dial floor, volatility, most held):", {y: keys[k[0]] for y, k in p.items() if y % 5 == 0 or y == first or keys[k[0]] != keys[p.get(y - 1, k)[0]]})
        w = W[p[max(p)][0], -1]
        print("   weights decided", P.index[dec[-1]].date(), {a: round(float(x), 3) for a, x in zip(A, w)}, "bills", round(1 - w.sum(), 3), "turnover a year", tn[p[max(p)][0]].round(2))
        n = pd.Series(P[A].fillna(0).to_numpy()[-1])
    return d, o, c, s


if __name__ == "__main__":
    X, I = R2.X, R3.panel().loc["2000-01-01":]
    side = {**SIDE}
    I2 = I.copy()
    pre = I2.index < "2020-01-01"
    I2.loc[pre, "DIV"] -= .03 / 252
    I3 = I.copy()
    I3["DIV"] = I3.JKR
    drag = lambda P, A: P.assign(**{a: P[a] - .005 / 252 for a in A if a not in ("DIV",)})
    U = (X, UA, side, USD_SETS, "1969-09-01", 1980, ((1980, 2026), (1980, 2003), (2004, 2026), (2015, 2026)))
    R = (I, IA, R3.SIDEI, IDR_SETS, "2001-02-01", 2006, ((2006, 2026), (2006, 2015), (2016, 2026)))
    for tag, T, sp in (("dollar", U, .015), ("rupiah", R, .03)):
        out = {}
        for n, kw, rep in [("headline 1x", {"verbose": True}, None), ("up to 1.5x", {"caps": (1., 1.5)}, None), ("up to 2x", {"caps": (1., 1.5, 2.)}, None), ("2x costs", {"cost": 2.}, None),
                      ("a week late", {"lag": 5}, None), ("5% bitcoin", {"btc": .05}, None), ("10% bitcoin", {"btc": .10, "verbose": True}, None), ("0.5% a year drag", {}, drag(T[0], T[1]))] + (
                     [("dividend basket -3%/y", {}, I2), ("index, not basket", {}, I3)] if tag == "rupiah" else []):
            a = list(T)
            if rep is not None:
                a[0] = rep
            d, o, c, s1 = chain(*a, spread=sp, **kw)
            s = s1 if rep is None else s   # the variants with a drag must not change the benchmark
            report(f"{tag} {n}", d, o, c, a[-1])
            out[n] = o
        q = d.year >= T[5]
        report("S&P", d, s, c, T[-1])
        v = out["headline 1x"][q].std() / s[q].std()
        report("S&P at same swings", d, v * s + (1 - v) * c, c, T[-1])
        if tag == "rupiah":
            for a in ("JKR", "DIV", "GLD", "cash"):
                report(a, d, I[a].fillna(0).to_numpy()[-len(d):] + (0 if a != "cash" else 1e-9 * np.arange(len(d)) % 2), c, T[-1])
        y = pd.DataFrame({"account": years(d[q], out["headline 1x"][q]), "btc10": years(d[q], out["10% bitcoin"][q]), "S&P": years(d[q], s[q])})
        print(y.T.astype(float).round(1).to_string(line_width=230))
        o = out["headline 1x"]
        b = y.account.idxmax()
        report(f"without {b}", d[d.year != b], o[d.year != b], c[d.year != b], T[-1][:1])
        w = 252 * 10
        g, h = pd.Series(np.log1p(o[q])).rolling(w).sum(), pd.Series(np.log1p(s[q])).rolling(w).sum()
        print("   ten-year spans that beat the S&P", round(float((g > h)[w:].mean()), 2), "worst ten years a year", round(float(np.expm1(g.min() / 10)) * 100, 1), "S&P", round(float(np.expm1(h.min() / 10)) * 100, 1))
        rng = np.random.default_rng(0)
        n, L = q.sum(), 126
        z = [np.concatenate([np.arange(k, k + L) % n for k in rng.integers(0, n, n // L + 1)])[:n] for _ in range(1000)]
        oo, ss = np.log1p(o[q]), np.log1p(s[q])
        dd = lambda x: 1 - np.exp((np.cumsum(x) - np.maximum.accumulate(np.cumsum(x))).min())
        t = np.array([(oo[i].sum() > ss[i].sum(), dd(oo[i]) < .5 * dd(ss[i]), dd(oo[i])) for i in z])
        print("   resampled half-years: beats S&P's return", t[:, 0].mean().round(2), "fall under half the S&P's", t[:, 1].mean().round(2), "chance of losing half", (t[:, 2] > .5).mean().round(3))
        pd.DataFrame({"date": d[q], "ret": o[q]}).to_csv(ME / f"returns_slow_{tag}.csv", index=False)
        pd.DataFrame({"date": d[q], "ret": out["10% bitcoin"][q]}).to_csv(ME / f"data/slow_{tag}_btc10.csv", index=False)

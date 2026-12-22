"""Judge a daily P&L alone and beside the Flow Book. Every design version goes through log(), so the count is honest."""
import numpy as np
import pandas as pd

import facts as X


def alts(B):
    """Average daily return of the top 80 coins without BTC and ETH, equal weight, membership known the day before."""
    U = ((B.med.rank(axis=1, ascending=False) <= 80) & (B.F["age"] >= 30)).shift(1, fill_value=False)
    r = B.ret.where(U).drop(columns=["binance:BTCUSDT", "binance:ETHUSDT"])
    return r.mean(axis=1)


def sr(x):
    return x.mean() / x.std() * np.sqrt(365)


def judge(x, fb, alt, x2=None):
    """x, x2 = daily P&L at 1x and 2x cost; fb = Flow Book daily P&L on the same days."""
    fb, alt = fb.reindex(x.index).fillna(0), alt.reindex(x.index).fillna(0)
    s = X.K.stat(x)
    o = X.K.odd(x.index)
    m, a, f = (v.resample("ME").sum() for v in (x, alt, fb))
    # equal risk: each scaled to the same volatility measured on the 90 days before
    vol = lambda v: v.rolling(90, min_periods=30).std().shift(1)  # noqa: E731
    k = lambda v: (.10 / np.sqrt(365) / vol(v)).clip(upper=5).fillna(0)  # noqa: E731
    mix = .5 * k(x) * x + .5 * k(fb) * fb
    fba = k(fb) * fb
    live = (k(x) > 0) & (k(fb) > 0)
    return dict(sr=s["sr"], yr=s["yr"], dd=s["dd"], mwin=s["mwin"], sr2x=sr(x2) if x2 is not None else np.nan,
                odd=sr(x[o]), even=sr(x[~o]), no10=sr(x.drop(x.nlargest(10).index)), t=s["sr"] * np.sqrt(len(x) / 365),
                rho=x.corr(fb), rho_m=m.corr(f), fbworst20=x[fb.nsmallest(20).index].mean() * 1e4,
                altup=m[a > 0].mean() * 100, altdn=m[a <= 0].mean() * 100, fb_altup=f[a > 0].mean() * 100, rho_alt=x.corr(alt),
                mix=sr(mix[live]), fb=sr(fba[live]), by=" ".join(f"{str(y)[2:]}:{v:+.0f}" for y, v in (x.groupby(x.index.year).sum() * 100).items()))


def log(rows, route):
    d = pd.DataFrame(rows)
    d.insert(0, "route", route)
    p = X.HERE / "versions.csv"
    old = pd.read_csv(p) if p.exists() else pd.DataFrame(columns=["route"])
    d = pd.concat([old[old.route != route], d], ignore_index=True)
    d.to_csv(p, index=False)
    print(f"{len(d)} versions logged in all")


def show(rows, cols="name sr sr2x odd even yr dd no10 rho fbworst20 altup altdn fb mix by".split()):
    print(pd.DataFrame(rows)[cols].round(2).to_string(index=False))

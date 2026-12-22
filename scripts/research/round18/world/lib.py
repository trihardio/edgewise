"""Engine for the WORLD lab. Weights are decided on closes up to day t and earn from the close of t+1 (one full day
late), so no same-close fill is assumed. Returns are in excess of the 3-month T-bill."""
from pathlib import Path

import numpy as np
import pandas as pd

import data as D

HERE = Path(__file__).parent
COST = 0.0005            # a side, brief
BORROW = 0.005           # a year on short ETF exposure (assumption: general collateral plus a margin)
SPREAD = 0.015           # a year over T-bills on gross exposure above 1x of equity (assumption: retail margin loan)
START = "2004-01-01"


class Data:
    def __init__(self, part="design"):
        rd = lambda f: pd.read_parquet(HERE / f"cache/{part}_{f}.parquet")
        self.adj, self.cl, self.op, self.hi, self.lo = (rd(f) for f in ("AdjClose", "Close", "Open", "High", "Low"))
        days = self.adj.index[self.cl["SPY"].notna()]
        self.adj, self.cl, self.op, self.hi, self.lo = (x.reindex(days) for x in (self.adj, self.cl, self.op, self.hi, self.lo))
        self.rates = rd("rates")
        self.days = days
        self.r = self.adj.pct_change(fill_method=None)
        # T-bill known the day before
        self.rf = (self.rates["DTB3"].reindex(days.union(self.rates.index)).ffill().shift(1).reindex(days) / 100 / 252).fillna(0)
        self.x = self.r.sub(self.rf, axis=0)

    def lagged_rate(self, s, days_late):
        """FRED monthly rates are averages dated on the 1st of the month, so they are usable only after the month ends."""
        q = self.rates[s].dropna()
        q.index = q.index + pd.Timedelta(days=days_late)
        return q.reindex(self.days.union(q.index)).ffill().reindex(self.days)


def vol(x, n=60):
    return x.rolling(n, min_periods=40).std() * np.sqrt(252)


def pnl(d, W, k=1, lag=2, start=START, lev=1.0, spread=True):
    """Daily excess return net of costs. W: weights as decided at each close."""
    W = (W * lev).reindex(d.days).fillna(0)
    held = W.shift(lag).fillna(0)
    x = d.x[W.columns].fillna(0)
    turn = held.diff().abs().sum(axis=1)
    short = held.clip(upper=0).abs().sum(axis=1)
    over = (held.abs().sum(axis=1) - 1).clip(lower=0)
    y = (held * x).sum(axis=1) - turn * COST * k - short * BORROW / 252
    if spread:
        y -= over * SPREAD / 252
    return y[start:]


def stat(y):
    y = y.dropna()
    eq = (1 + y).cumprod()
    s = y.std() * np.sqrt(252)
    return dict(sr=y.mean() * 252 / s if s else 0, yr=100 * y.mean() * 252, vol=100 * s,
                dd=100 * (1 - eq / eq.cummax()).max(), t=y.mean() / y.std() * np.sqrt(len(y)) if s else 0)


def halves(y):
    odd = y.index.quarter % 2 == 1
    return stat(y[odd])["sr"], stat(y[~odd])["sr"]


def hold(W, every):
    """Refresh the weights only on the last trading day of each week ('W') or month ('M')."""
    p = W.index.to_period(every)
    last = np.r_[p[1:] != p[:-1], False]        # the final row is not known to be a period end
    return W.where(pd.Series(last, W.index), np.nan).ffill()


def scale(d, W, target=.10, cap=4.0, n=60):
    """Size the whole book to a target volatility from its own trailing covariance (hypothetical past pnl of W today)."""
    X = d.x[W.columns].fillna(0).to_numpy()
    w = W.fillna(0).to_numpy()
    out = np.full(len(W), np.nan)
    for i in range(n, len(W)):
        out[i] = np.std(X[i - n + 1:i + 1] @ w[i]) * np.sqrt(252)
    k = pd.Series(target / np.where(out > 1e-6, out, np.nan), W.index)
    G = W.mul(k, axis=0)
    return G.mul((cap / G.abs().sum(axis=1)).clip(upper=1), axis=0)


BLOCKS = {"EQ": D.EQ + D.RE, "BD": D.BD, "CM": D.CM, "FX": D.FX}


def rp(d, blocks=BLOCKS, warm=252):
    """Inverse-volatility weights, equal risk to each block. An asset joins after a year of bars."""
    out = []
    for b in blocks.values():
        ok = d.r[b].notna().cumsum() >= warm
        iv = (1 / vol(d.r[b])).where(ok)
        out.append(iv.div(iv.notna().sum(axis=1), axis=0))
    W = pd.concat(out, axis=1)
    return W.loc[:, ~W.columns.duplicated()].fillna(0)


def tsmom(d, cols, looks):
    """Average sign of the excess return over several lookbacks."""
    lx = np.log1p(d.x[cols]).fillna(0).cumsum().where(d.r[cols].notna())
    return sum(np.sign(lx - lx.shift(n)) for n in looks) / len(looks)

"""Round 19 flow book lab: panel, facts, book engine, statistics, trial log.

Day d's weights use bars closed by the end of day d-1 and trade at d's open (00:00 UTC). Costs are charged on the real
turnover: the target change plus the drift since yesterday (round 17 charged the target change only). Binance perps only.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R17, R18 = HERE.parents[1] / "round17/data", HERE.parents[1] / "round18/sleeves"
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
START = pd.Timestamp("2020-09-01", tz="UTC")


class Panel:
    def __init__(self, end=None):
        rd = lambda p: pd.read_parquet(p)  # noqa: E731
        c = rd(R17 / "close.parquet")
        cols = [k for k in c if k.startswith("binance:")]
        idx = c.index if end is None else c.index[c.index < end]
        g = lambda k, d=R17: rd(d / f"{k}.parquet").reindex(index=idx, columns=cols).astype(float)  # noqa: E731
        self.idx, self.cols = idx, cols
        self.o, self.h, self.l, self.c = (g(k) for k in ("open", "high", "low", "close"))
        self.qv, self.taker, self.fund, self.fp = g("qv"), g("taker"), g("fund"), g("fund_pnl").fillna(0)
        self.ret = (self.o.shift(-1) / self.o - 1).fillna(self.c / self.o - 1)      # a coin that dies exits at its last close
        self.net = self.ret.fillna(0) - self.fp
        self.med = self.qv.rolling(30, min_periods=15).median()
        self.age = self.c.notna().cumsum().where(self.c.notna())
        self.vol = self.c.pct_change(fill_method=None).rolling(30, min_periods=20).std()
        self.side = np.array([5e-4 + (2e-4 if k.split(":")[1] in MAJ else 1e-3) for k in cols])
        self.rank = self.med.rank(axis=1, ascending=False)

    def fact(self, k):
        return pd.read_parquet(R18 / f"cache/facts_full/{k}.parquet").reindex(index=self.idx, columns=self.cols).astype(float)

    def uni(self, top, min_qv=2e6, age=30):
        return (self.rank <= top) & (self.med >= min_qv) & (self.age >= age)


def pct(x, u):
    return x.where(u).rank(axis=1, pct=True) - 0.5


def fifths(P, S, q=.2, iv=True, min_names=15):
    """Round 17 legs: top and bottom q of score S, inverse volatility, each leg half the book."""
    rk = S.rank(axis=1, pct=True)
    w = 1 / P.vol.clip(lower=.01) if iv else S.notna().astype(float)
    L, K = w.where(rk > 1 - q), w.where(rk <= q)
    T = .5 * L.div(L.sum(axis=1), axis=0).fillna(0) - .5 * K.div(K.sum(axis=1), axis=0).fillna(0)
    return T.mul((S.notna().sum(axis=1) >= min_names).astype(float), axis=0)


def hold(T, H):
    return T.rolling(H, min_periods=1).mean()


def base(P):
    """The live Flow Book's targets (row d decided on day d's close)."""
    t7, f3 = P.taker.rolling(7, min_periods=5).mean(), P.fund.rolling(3, min_periods=2).mean()
    out = 0
    for top in (40, 80):
        u = P.uni(top)
        T = fifths(P, (pct(t7, u) - pct(f3, u)).where(u))
        out = out + hold(T, 7) + hold(T, 14)
    return out / 4


def pnl(P, T, k=1.0, lag=1, drift=True, parts=False):
    """Daily return of targets T, traded `lag` days after the deciding close's day. k scales every cost."""
    W = T.shift(lag).fillna(0).to_numpy()
    gross = (W * P.net.to_numpy()).sum(1)
    prev = np.vstack([np.zeros(W.shape[1]), W[:-1]])
    if drift:
        r = P.ret.fillna(0).to_numpy()
        r1 = np.vstack([np.zeros(W.shape[1]), r[:-1]])
        prev = prev * (1 + r1) / (1 + np.r_[0, gross[:-1]])[:, None]
    dW = np.abs(W - prev)
    cost = k * (dW * P.side).sum(1)
    x = pd.Series(gross - cost, P.idx)
    return (x, pd.Series(dW.sum(1), P.idx)) if parts else x


def stat(x, ann=365):
    x = x.dropna()
    eq = (1 + x).cumprod()
    m = (1 + x).resample("ME").prod() - 1
    yrs = len(x) / ann
    return dict(sr=x.mean() / x.std() * np.sqrt(ann), cagr=(eq.iloc[-1] ** (1 / yrs) - 1) * 100,
                dd=(1 - eq / np.maximum(eq.cummax(), 1)).max() * 100, mwin=(m > 0).mean() * 100, vol=x.std() * np.sqrt(ann) * 100)


def years(x):
    return " ".join(f"{y % 100}:{v * 100:+.0f}" for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items())


def line(nm, x, log=None, start=START):
    x = x[x.index >= start]
    s = stat(x)
    print(f"{nm:38} sr{s['sr']:5.2f} cagr{s['cagr']:6.1f} dd{s['dd']:5.1f} vol{s['vol']:5.1f} m+{s['mwin']:3.0f} | {years(x)}", flush=True)
    if log:
        with open(HERE / "trials.csv", "a", newline="") as f:
            csv.writer(f).writerow([log, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), years(x)])
    return s


def pnl_maker(P, T, w="4h", k=1.0, parts=False):
    """As pnl(), but every trade pays what a resting order placed at 00:15 paid that day on that coin (maker.py)."""
    W = T.shift(1).fillna(0).to_numpy()
    gross = (W * P.net.to_numpy()).sum(1)
    r = P.ret.fillna(0).to_numpy()
    prev = np.vstack([np.zeros(W.shape[1]), W[:-1]])
    prev = prev * (1 + np.vstack([np.zeros(W.shape[1]), r[:-1]])) / (1 + np.r_[0, gross[:-1]])[:, None]
    dW = W - prev
    b, s = (np.load(HERE / f"data/exec_{a}_{w}.npy")[:len(W)] for a in ("buy", "sell"))
    b, s = np.where(np.isnan(b), P.side, b), np.where(np.isnan(s), P.side, s)
    cost = (np.clip(dW, 0, None) * b + np.clip(-dW, 0, None) * s).sum(1)
    if parts:
        return pd.Series(cost, P.idx), pd.Series((np.abs(dW) * P.side).sum(1), P.idx)
    return pd.Series(gross - k * cost, P.idx)

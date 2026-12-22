"""Hourly panel, features and scoring. Decision at the close of bar t, trade at the open of bar t+1."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
START = pd.Timestamp("2020-07-01", tz="UTC")
MAJ = ("binance:BTCUSDT", "binance:ETHUSDT")


def load(tag="d", fields=("open", "high", "low", "close", "quote_volume", "taker", "fund")):
    return {k: pd.read_parquet(HERE / f"cache/{tag}_{k}.parquet") for k in fields}


def universe(P, top=100, min_qv=2e6, age_h=720):
    """Rank by the median daily volume of the 30 days that ended before today; known at 00:00."""
    qv, c = P["quote_volume"], P["close"]
    d = qv.resample("D").sum(min_count=12)
    med = d.rolling(30, min_periods=15).median().shift(1)
    u = (med.rank(axis=1, ascending=False) <= top) & (med >= min_qv)
    return u.reindex(c.index, method="ffill") & (c.notna().cumsum() >= age_h) & c.notna()


def fwd(P, h):
    """Long from the next open, h hours, minus funding paid. A coin that dies is held to its last close."""
    o, c = P["open"], P["close"]
    ex = o.shift(-1 - h).fillna(c.ffill(limit=h + 1).shift(-h))
    fu = P["fund"].fillna(0).rolling(h).sum().shift(-h) if h > 1 else P["fund"].fillna(0).shift(-1)
    y = ex / o.shift(-1) - 1 - fu
    y.iloc[-1 - h:] = np.nan
    return y.astype(np.float32)


def rsum(x, n):
    return x.rolling(n, min_periods=max(1, int(n * .8))).sum()


def base(P):
    c = P["close"]
    r = c.pct_change(fill_method=None)
    b = r["binance:BTCUSDT"]
    beta = r.rolling(720, min_periods=360).cov(b).div(b.rolling(720, min_periods=360).var(), axis=0).clip(0, 3)
    resid = r - beta.shift(1).mul(b, axis=0)
    sig = resid.rolling(720, min_periods=360).std()
    return r.astype(np.float32), beta.astype(np.float32), resid.astype(np.float32), sig.astype(np.float32)


def rowstats(X, Y, U, minn=25):
    """Per hour: rank IC, top fifth mean, bottom fifth mean, universe mean (numpy, all hours)."""
    ok = U.to_numpy() & np.isfinite(X.to_numpy()) & np.isfinite(Y.to_numpy())
    rx = X.where(ok).rank(axis=1, pct=True).to_numpy(np.float32)
    ry = Y.where(ok).rank(axis=1, pct=True).to_numpy(np.float32)
    y = np.where(ok, Y.to_numpy(), 0)
    n = ok.sum(1)
    good = n >= minn
    zx, zy = np.where(ok, rx, 0), np.where(ok, ry, 0)
    with np.errstate(all="ignore"):
        mx, my = zx.sum(1) / n, zy.sum(1) / n
        cov = (zx * zy).sum(1) / n - mx * my
        ic = cov / np.sqrt(((zx ** 2).sum(1) / n - mx ** 2) * ((zy ** 2).sum(1) / n - my ** 2))
        T, B = ok & (rx > .8), ok & (rx <= .2)
        top, bot = (y * T).sum(1) / T.sum(1), (y * B).sum(1) / B.sum(1)
        avg = y.sum(1) / n
    out = pd.DataFrame({"ic": ic, "top": top, "bot": bot, "avg": avg}, index=X.index)
    out[~good] = np.nan
    return out, T, B


def turn(T, B, h):
    """Share of the two fifths that is replaced after h hours."""
    f = lambda M: 1 - (M[h:] & M[:-h]).sum() / max(M[h:].sum(), 1)  # noqa: E731
    return (f(T) + f(B)) / 2


def tw(s):
    """t-stat on weekly block means (overlap inside a week cancels)."""
    w = s.dropna().resample("W").mean().dropna()
    return w.mean() / w.std() * np.sqrt(len(w)) if len(w) > 10 else np.nan


def odd(i):
    return i.quarter % 2 == 1

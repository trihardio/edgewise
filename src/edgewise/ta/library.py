"""Extended indicator library: what retail, quant and institutional desks commonly use.

All functions are causal (value at bar t uses data ≤ t). Approximations are labelled:
true order-flow (delta/CVD/footprint) needs trade-level data, so `bar_delta`/`cvd` here are OHLCV
estimates. Real versions arrive with `data.trades` (Phase 3).
Knowledge map: vault/10-Strategies/Indicators.md · DSL reference: docs/strategy-dsl.md
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from edgewise.ta.indicators import atr, ema, rsi, sma, true_range

# ── Trend ────────────────────────────────────────────────────


def wma(x: pd.Series, n: int) -> pd.Series:
    w = np.arange(1, n + 1, dtype=float)
    return x.rolling(n, min_periods=n).apply(lambda a: np.dot(a, w) / w.sum(), raw=True)


def hma(x: pd.Series, n: int) -> pd.Series:
    """Hull moving average."""
    return wma(2 * wma(x, max(n // 2, 1)) - wma(x, n), max(int(np.sqrt(n)), 1))


def dema(x: pd.Series, n: int) -> pd.Series:
    e = ema(x, n)
    return 2 * e - ema(e, n)


def tema(x: pd.Series, n: int) -> pd.Series:
    e1 = ema(x, n)
    e2 = ema(e1, n)
    return 3 * e1 - 3 * e2 + ema(e2, n)


def macd(x: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> tuple[pd.Series, pd.Series, pd.Series]:
    line = ema(x, fast) - ema(x, slow)
    sig = line.ewm(span=signal, adjust=False, min_periods=signal).mean()
    return line, sig, line - sig


def adx(df: pd.DataFrame, n: int = 14) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Returns (adx, +DI, -DI)."""
    up, dn = df["high"].diff(), -df["low"].diff()
    plus_dm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    minus_dm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    tr = true_range(df).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    pdi = 100 * plus_dm.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / tr
    mdi = 100 * minus_dm.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / tr
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return dx.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(), pdi, mdi


def supertrend(df: pd.DataFrame, n: int = 10, mult: float = 3.0) -> tuple[pd.Series, pd.Series]:
    """Returns (line, direction) with direction +1 up / -1 down."""
    a = atr(df, n).to_numpy()
    hl2 = ((df["high"] + df["low"]) / 2).to_numpy()
    c = df["close"].to_numpy()
    up, dn = hl2 - mult * a, hl2 + mult * a
    line, dirn = np.full(len(c), np.nan), np.zeros(len(c))
    fu, fd, d = np.nan, np.nan, 1
    for i in range(len(c)):
        if np.isnan(a[i]):
            continue
        fu = up[i] if np.isnan(fu) or c[i - 1] < fu else max(up[i], fu)
        fd = dn[i] if np.isnan(fd) or c[i - 1] > fd else min(dn[i], fd)
        d = 1 if c[i] > fd else (-1 if c[i] < fu else d)
        line[i], dirn[i] = (fu if d == 1 else fd), d
    return pd.Series(line, index=df.index), pd.Series(dirn, index=df.index)


def ichimoku(df: pd.DataFrame, t: int = 9, k: int = 26, s: int = 52) -> dict[str, pd.Series]:
    """Tenkan, kijun and the cloud *as it is displayed at bar t* (spans computed k bars ago).
    Chikou span is omitted on purpose: it is plotted backwards and leaks the future in backtests."""
    mid = lambda n: (df["high"].rolling(n).max() + df["low"].rolling(n).min()) / 2  # noqa: E731
    tenkan, kijun = mid(t), mid(k)
    return {"tenkan": tenkan, "kijun": kijun,
            "senkou_a": ((tenkan + kijun) / 2).shift(k), "senkou_b": mid(s).shift(k)}


def donchian(df: pd.DataFrame, n: int = 20) -> tuple[pd.Series, pd.Series, pd.Series]:
    up, lo = df["high"].rolling(n).max(), df["low"].rolling(n).min()
    return up, lo, (up + lo) / 2


def linreg_slope(x: pd.Series, n: int = 20) -> pd.Series:
    t = np.arange(n, dtype=float)
    t -= t.mean()
    return x.rolling(n, min_periods=n).apply(lambda a: np.dot(t, a - a.mean()) / np.dot(t, t), raw=True)


# ── Momentum / oscillators ───────────────────────────────────


def stoch(df: pd.DataFrame, k: int = 14, d: int = 3, smooth: int = 3) -> tuple[pd.Series, pd.Series]:
    ll, hh = df["low"].rolling(k).min(), df["high"].rolling(k).max()
    raw = 100 * (df["close"] - ll) / (hh - ll).replace(0, np.nan)
    kk = raw.rolling(smooth).mean()
    return kk, kk.rolling(d).mean()


def stoch_rsi(x: pd.Series, rsi_n: int = 14, stoch_n: int = 14, k: int = 3, d: int = 3) -> tuple[pd.Series, pd.Series]:
    """Stochastic RSI (Chande & Kroll 1994), 0-100, TradingView defaults. RSI inside its own stoch_n-bar range, then
    SMA(k) and SMA(d). NaN while any window is short, and where RSI was flat over the window (range 0)."""
    r = rsi(x, rsi_n)
    ll, hh = r.rolling(stoch_n).min(), r.rolling(stoch_n).max()
    kk = (100 * (r - ll) / (hh - ll).replace(0, np.nan)).rolling(k).mean()
    return kk, kk.rolling(d).mean()


def cci(df: pd.DataFrame, n: int = 20) -> pd.Series:
    tp = (df["high"] + df["low"] + df["close"]) / 3
    md = tp.rolling(n).apply(lambda a: np.mean(np.abs(a - a.mean())), raw=True)
    return (tp - tp.rolling(n).mean()) / (0.015 * md)


def williams_r(df: pd.DataFrame, n: int = 14) -> pd.Series:
    hh, ll = df["high"].rolling(n).max(), df["low"].rolling(n).min()
    return -100 * (hh - df["close"]) / (hh - ll).replace(0, np.nan)


def roc(x: pd.Series, n: int = 10) -> pd.Series:
    return 100 * (x / x.shift(n) - 1)


# ── Volatility ───────────────────────────────────────────────


def keltner(df: pd.DataFrame, n: int = 20, mult: float = 2.0) -> tuple[pd.Series, pd.Series, pd.Series]:
    mid = ema(df["close"], n)
    a = atr(df, n)
    return mid + mult * a, mid - mult * a, mid


def hist_vol(x: pd.Series, n: int = 20, periods_per_year: int = 365) -> pd.Series:
    """Annualised realised volatility (%) of log returns."""
    return 100 * np.log(x).diff().rolling(n).std() * np.sqrt(periods_per_year)


def bb_width(x: pd.Series, n: int = 20, k: float = 2.0) -> pd.Series:
    m, sd = sma(x, n), x.rolling(n).std()
    return (2 * k * sd) / m


def squeeze_on(df: pd.DataFrame, n: int = 20) -> pd.Series:
    """TTM-style squeeze: Bollinger Bands inside Keltner Channels (volatility contraction)."""
    m, sd = sma(df["close"], n), df["close"].rolling(n).std()
    ku, kl, _ = keltner(df, n, 1.5)
    return ((m + 2 * sd) < ku) & ((m - 2 * sd) > kl)


# ── Volume / flow ────────────────────────────────────────────


def obv(df: pd.DataFrame) -> pd.Series:
    return (np.sign(df["close"].diff()).fillna(0) * df["volume"]).cumsum()


def mfi(df: pd.DataFrame, n: int = 14) -> pd.Series:
    tp = (df["high"] + df["low"] + df["close"]) / 3
    flow = tp * df["volume"]
    pos = flow.where(tp > tp.shift(1), 0.0).rolling(n).sum()
    neg = flow.where(tp < tp.shift(1), 0.0).rolling(n).sum()
    return 100 - 100 / (1 + pos / neg.replace(0, np.nan))


def cmf(df: pd.DataFrame, n: int = 20) -> pd.Series:
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    mfv = ((df["close"] - df["low"]) - (df["high"] - df["close"])) / rng * df["volume"]
    return mfv.rolling(n).sum() / df["volume"].rolling(n).sum()


def anchored_vwap(df: pd.DataFrame, anchor: str = "D") -> pd.Series:
    """VWAP reset each period: 'D' day, 'W' week, 'M' month (UTC)."""
    tp = (df["high"] + df["low"] + df["close"]) / 3
    idx = df.index.tz_convert(None) if df.index.tz is not None else df.index
    key = {"D": idx.floor("D"), "W": idx.to_period("W").start_time,
           "M": idx.to_period("M").start_time}[anchor.upper()]
    key = np.asarray(key)
    return (tp * df["volume"]).groupby(key).cumsum() / df["volume"].groupby(key).cumsum()


def rel_volume(df: pd.DataFrame, n: int = 20) -> pd.Series:
    return df["volume"] / sma(df["volume"], n)


def bar_delta(df: pd.DataFrame) -> pd.Series:
    """OHLCV *estimate* of buy-minus-sell volume (close location in the bar). Not real delta."""
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    return (df["volume"] * (2 * df["close"] - df["high"] - df["low"]) / rng).fillna(0)


def cvd(df: pd.DataFrame, n: int | None = None) -> pd.Series:
    """Cumulative (or rolling-n) estimated delta. Real CVD needs trade data (data.trades)."""
    d = bar_delta(df)
    return d.cumsum() if not n else d.rolling(int(n)).sum()


def poc(df: pd.DataFrame, n: int = 100, bins: int = 30) -> pd.Series:
    """Rolling volume-profile point of control over the last n bars (typical price × volume)."""
    tp = ((df["high"] + df["low"] + df["close"]) / 3).to_numpy()
    vol = df["volume"].to_numpy()
    out = np.full(len(tp), np.nan)
    for i in range(n - 1, len(tp)):
        w, v = tp[i - n + 1:i + 1], vol[i - n + 1:i + 1]
        hist, edges = np.histogram(w, bins=bins, weights=v)
        j = int(hist.argmax())
        out[i] = (edges[j] + edges[j + 1]) / 2
    return pd.Series(out, index=df.index)


# ── Levels: liquidity, pivots, Fibonacci ─────────────────────


def prior_period(df: pd.DataFrame, period: str = "D") -> pd.DataFrame:
    """Previous completed day/week high, low, close, forward-filled onto intraday bars."""
    idx = df.index.tz_convert("UTC") if df.index.tz is not None else df.index
    rule = {"D": "1D", "W": "W-SUN", "M": "MS"}[period.upper()]
    agg = df.set_axis(idx).resample(rule).agg({"high": "max", "low": "min", "close": "last"}).shift(1)
    return agg.reindex(idx, method="ffill").set_axis(df.index)


def day_extreme(df: pd.DataFrame, kind: str, tz: str = "UTC") -> pd.Series:
    """Running high or low of the current calendar day in `tz`, up to and including this bar (resets at local midnight).
    On the last bar of the day it is the whole day's high/low, so it equals the "previous 24 hours" range at 00:00."""
    idx = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
    day = idx.tz_convert(tz).normalize()
    g = (df["high"] if kind == "high" else df["low"]).groupby(day)
    return g.cummax() if kind == "high" else g.cummin()


def pivots_classic(df: pd.DataFrame, period: str = "D") -> dict[str, pd.Series]:
    p = prior_period(df, period)
    pp = (p["high"] + p["low"] + p["close"]) / 3
    rng = p["high"] - p["low"]
    return {"p": pp, "r1": 2 * pp - p["low"], "s1": 2 * pp - p["high"],
            "r2": pp + rng, "s2": pp - rng, "r3": p["high"] + 2 * (pp - p["low"]),
            "s3": p["low"] - 2 * (p["high"] - pp)}


def fib_level(df: pd.DataFrame, level: float, n: int = 100, direction: str = "up") -> pd.Series:
    """Fibonacci retracement of the last n-bar range.
    direction='up'  (impulse low→high): level measured DOWN from the high (0.618 = golden pocket).
    direction='down' (impulse high→low): level measured UP from the low."""
    hh, ll = df["high"].rolling(n).max(), df["low"].rolling(n).min()
    return hh - (hh - ll) * level if direction == "up" else ll + (hh - ll) * level


def fib_ext(df: pd.DataFrame, level: float, n: int = 100, direction: str = "up") -> pd.Series:
    """Fibonacci extension beyond the range (1.272, 1.618, 2.0 …) as a target level."""
    hh, ll = df["high"].rolling(n).max(), df["low"].rolling(n).min()
    return ll + (hh - ll) * level if direction == "up" else hh - (hh - ll) * level


def _equal_pivots(df: pd.DataFrame, col: str, kind: str, n: int, tol_atr: float) -> pd.Series:
    from edgewise.ta.structure import _pivots

    piv = _pivots(df[col], n, kind)
    last = piv.ffill()
    prev = piv.dropna().shift(1).reindex(df.index).ffill()
    return ((last - prev).abs() <= tol_atr * atr(df, 14)).fillna(False)


def equal_highs(df: pd.DataFrame, n: int = 3, tol_atr: float = 0.1) -> pd.Series:
    """Two most recent confirmed swing highs within tol × ATR → resting buy-side liquidity (EQH)."""
    return _equal_pivots(df, "high", "high", n, tol_atr)


def equal_lows(df: pd.DataFrame, n: int = 3, tol_atr: float = 0.1) -> pd.Series:
    """Equal lows (EQL) → resting sell-side liquidity."""
    return _equal_pivots(df, "low", "low", n, tol_atr)


# ── Statistics (quant) ───────────────────────────────────────


def zscore(x: pd.Series, n: int = 20) -> pd.Series:
    return (x - x.rolling(n).mean()) / x.rolling(n).std()


def percent_rank(x: pd.Series, n: int = 100) -> pd.Series:
    return x.rolling(n).apply(lambda a: (a[:-1] < a[-1]).mean() * 100, raw=True)


def efficiency_ratio(x: pd.Series, n: int = 10) -> pd.Series:
    """Kaufman efficiency ratio: 1 = straight trend, 0 = pure noise."""
    return (x - x.shift(n)).abs() / x.diff().abs().rolling(n).sum()


def variance_ratio(x: pd.Series, q: int = 5, n: int = 250) -> pd.Series:
    """Rolling variance ratio of log prices over the last n bars: variance of q-bar changes / (q x variance of 1-bar
    changes). Above 1 = moves persist (trend), below 1 = they reverse; 1 = random walk (vault: Variance Ratio and
    Hurst). shortcut: plain rolling form, no Lo-MacKinlay small-sample correction or z; quant/diagnostics for the test."""
    lx = np.log(x.where(x > 0))
    return lx.diff(q).rolling(n).var() / (q * lx.diff().rolling(n).var())


def autocorr(x: pd.Series, n: int = 60, lag: int = 1) -> pd.Series:
    """Rolling autocorrelation of 1-bar returns at `lag` over the last n bars (vault: Autocorrelation and Ljung-Box)."""
    r = x.pct_change()
    return r.rolling(n).corr(r.shift(lag))


def heikin_ashi_close(df: pd.DataFrame) -> pd.Series:
    return (df["open"] + df["high"] + df["low"] + df["close"]) / 4

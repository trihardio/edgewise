"""Market-structure detectors shared by ICT and SMC (Decision D-006).

Lookahead rule: a swing at bar t is only *known* at bar t+n (it needs n bars on the right).
Every series here is aligned to the bar where the information becomes available.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _pivots(x: pd.Series, n: int, kind: str) -> pd.Series:
    """Pivot value placed at the CONFIRMATION bar (t + n), NaN elsewhere."""
    w = 2 * n + 1
    roll = x.rolling(w, center=True, min_periods=w)
    ext = roll.max() if kind == "high" else roll.min()
    is_pivot = x == ext
    return x.where(is_pivot).shift(n)  # shift → only known n bars later


def swing_high(df: pd.DataFrame, n: int = 3) -> pd.Series:
    """Level of the most recent confirmed swing high (forward-filled)."""
    return _pivots(df["high"], n, "high").ffill()


def swing_low(df: pd.DataFrame, n: int = 3) -> pd.Series:
    """Level of the most recent confirmed swing low (forward-filled)."""
    return _pivots(df["low"], n, "low").ffill()


def bos_up(df: pd.DataFrame, n: int = 3) -> pd.Series:
    """Bullish break of structure: close crosses above the last confirmed swing high."""
    sh = swing_high(df, n)
    return (df["close"] > sh) & (df["close"].shift(1) <= sh.shift(1))


def bos_down(df: pd.DataFrame, n: int = 3) -> pd.Series:
    sl = swing_low(df, n)
    return (df["close"] < sl) & (df["close"].shift(1) >= sl.shift(1))


def sweep_low(df: pd.DataFrame, n: int = 3) -> pd.Series:
    """Liquidity sweep of sell-side: wick below the last swing low, close back above it."""
    sl = swing_low(df, n).shift(1)
    return (df["low"] < sl) & (df["close"] > sl)


def sweep_high(df: pd.DataFrame, n: int = 3) -> pd.Series:
    sh = swing_high(df, n).shift(1)
    return (df["high"] > sh) & (df["close"] < sh)


def _recent(flag: pd.Series, lookback: int) -> pd.Series:
    return flag.astype(float).rolling(int(lookback), min_periods=1).max().fillna(0).astype(bool)


def fvg_bull_formed(df: pd.DataFrame, min_atr: float = 0.0, atr_s: pd.Series | None = None) -> pd.Series:
    """Bullish FVG completes at bar t when low[t] > high[t-2]."""
    gap = df["low"] - df["high"].shift(2)
    ok = gap > 0
    if min_atr and atr_s is not None:
        ok &= gap >= min_atr * atr_s
    return ok


def fvg_bear_formed(df: pd.DataFrame, min_atr: float = 0.0, atr_s: pd.Series | None = None) -> pd.Series:
    gap = df["low"].shift(2) - df["high"]
    ok = gap > 0
    if min_atr and atr_s is not None:
        ok &= gap >= min_atr * atr_s
    return ok


def fvg_bull(df: pd.DataFrame, lookback: int = 10) -> pd.Series:
    """True if a bullish FVG formed within the last `lookback` bars."""
    return _recent(fvg_bull_formed(df), lookback)


def fvg_bear(df: pd.DataFrame, lookback: int = 10) -> pd.Series:
    return _recent(fvg_bear_formed(df), lookback)


def _last_zone(formed: pd.Series, top: pd.Series, bottom: pd.Series, lookback: int):
    idx = np.arange(len(formed))
    last_i = pd.Series(np.where(formed.values, idx, np.nan), index=formed.index).ffill()
    t = top.where(formed).ffill()
    b = bottom.where(formed).ffill()
    fresh = (pd.Series(idx, index=formed.index) - last_i) <= lookback
    return t.where(fresh), b.where(fresh)


def in_fvg_bull(df: pd.DataFrame, lookback: int = 20) -> pd.Series:
    """Price trades back into the most recent bullish FVG (formed ≤ lookback bars ago)."""
    formed = fvg_bull_formed(df)
    top, bottom = _last_zone(formed, df["low"], df["high"].shift(2), lookback)
    top, bottom = top.shift(1), bottom.shift(1)  # zone must exist before this bar
    return (df["low"] <= top) & (df["close"] >= bottom)


def in_fvg_bear(df: pd.DataFrame, lookback: int = 20) -> pd.Series:
    formed = fvg_bear_formed(df)
    bottom, top = _last_zone(formed, df["high"], df["low"].shift(2), lookback)
    top, bottom = top.shift(1), bottom.shift(1)
    return (df["high"] >= bottom) & (df["close"] <= top)


def range_position(df: pd.DataFrame, n: int = 50) -> pd.Series:
    """0 = range low, 1 = range high, over the last n bars."""
    hh = df["high"].rolling(n, min_periods=n).max()
    ll = df["low"].rolling(n, min_periods=n).min()
    return (df["close"] - ll) / (hh - ll).replace(0, np.nan)


def discount(df: pd.DataFrame, n: int = 50) -> pd.Series:
    return range_position(df, n) < 0.5


def premium(df: pd.DataFrame, n: int = 50) -> pd.Series:
    return range_position(df, n) > 0.5

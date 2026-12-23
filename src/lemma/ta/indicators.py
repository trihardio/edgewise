"""Vectorised indicators. Every function uses only data up to each bar (no lookahead)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def sma(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(int(n), min_periods=int(n)).mean()


def ema(x: pd.Series, n: int) -> pd.Series:
    return x.ewm(span=int(n), adjust=False, min_periods=int(n)).mean()


def rsi(x: pd.Series, n: int = 14) -> pd.Series:
    d = x.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = up / dn.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(100.0).where(dn.notna())


def true_range(df: pd.DataFrame) -> pd.Series:
    pc = df["close"].shift(1)
    return pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()],
                     axis=1).max(axis=1)


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    return true_range(df).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def highest(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(int(n), min_periods=int(n)).max()


def lowest(x: pd.Series, n: int) -> pd.Series:
    return x.rolling(int(n), min_periods=int(n)).min()


def bb_upper(x: pd.Series, n: int = 20, k: float = 2.0) -> pd.Series:
    return sma(x, n) + k * x.rolling(int(n), min_periods=int(n)).std()


def bb_lower(x: pd.Series, n: int = 20, k: float = 2.0) -> pd.Series:
    return sma(x, n) - k * x.rolling(int(n), min_periods=int(n)).std()


def rolling_vwap(df: pd.DataFrame, n: int = 20) -> pd.Series:
    tp = (df["high"] + df["low"] + df["close"]) / 3
    return (tp * df["volume"]).rolling(int(n)).sum() / df["volume"].rolling(int(n)).sum()


def crosses_above(a: pd.Series, b: pd.Series | float) -> pd.Series:
    b = b if isinstance(b, pd.Series) else pd.Series(b, index=a.index)
    return (a > b) & (a.shift(1) <= b.shift(1))


def crosses_below(a: pd.Series, b: pd.Series | float) -> pd.Series:
    b = b if isinstance(b, pd.Series) else pd.Series(b, index=a.index)
    return (a < b) & (a.shift(1) >= b.shift(1))


def rising(x: pd.Series, n: int = 1) -> pd.Series:
    return x > x.shift(int(n))


def falling(x: pd.Series, n: int = 1) -> pd.Series:
    return x < x.shift(int(n))

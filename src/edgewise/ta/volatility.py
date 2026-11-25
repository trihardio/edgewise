"""Range-based volatility estimators: annualised volatility (%) over a rolling window of `n` bars.

All use log prices of each bar: o = ln(open), h = ln(high), l = ln(low), c = ln(close), c₋₁ = the previous close.

    close_to_close   sample variance of c - c₋₁                                    (the classic; = hist_vol)
    parkinson        mean((h - l)²) / (4 ln 2)                                      Parkinson (1980)
    garman_klass     mean(½(h - l)² - (2 ln 2 - 1)(c - o)²)                         Garman & Klass (1980)
    rogers_satchell  mean((h - c)(h - o) + (l - c)(l - o))                          Rogers & Satchell (1991)
    gkyz             mean((o - c₋₁)² + ½(h - l)² - (2 ln 2 - 1)(c - o)²)            Garman-Klass with the opening jump
    yang_zhang       var(o - c₋₁) + k·var(c - o) + (1 - k)·rogers_satchell,         Yang & Zhang (2000), J. Business 73(3)
                     k = 0.34 / (1.34 + (n + 1) / (n - 1))

What each assumes: Parkinson and Garman-Klass assume no drift and no opening jumps; Rogers-Satchell allows drift but not
jumps; Yang-Zhang allows both and has the smallest variance of the unbiased OHLC estimators (n ≥ 2). On a market that
trades around the clock (crypto) the open is the previous close, so the jump term is ~0 and Yang-Zhang ~ Rogers-Satchell
plus a share of open-to-close variance. Every range estimator reads only the bar's own OHLC and the previous close, so
the rolling values are causal (no lookahead).

`periods_per_year` turns per-bar variance into annual terms: 365 for daily crypto, 2190 for 4h crypto, about 242 for IDX
daily and 252 for US daily (backtest.metrics.BARS_PER_YEAR has the crypto values).
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

LN2 = math.log(2)
GK_C = 2 * LN2 - 1


def _logs(df: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    o, h, lo, c = (np.log(df[k].astype(float).where(df[k] > 0)) for k in ("open", "high", "low", "close"))
    return o, h, lo, c


def _annual(var: pd.Series, periods_per_year: float) -> pd.Series:
    """Per-bar variance → annualised volatility in %. A negative estimate (possible for Garman-Klass) reads as 0."""
    return 100 * np.sqrt(var.clip(lower=0) * float(periods_per_year))


def _n(n: int, least: int = 1) -> int:
    n = int(n)
    if n < least:
        raise ValueError(f"window n must be at least {least}")
    return n


def close_to_close(df: pd.DataFrame, n: int = 20, periods_per_year: float = 365) -> pd.Series:
    c = _logs(df)[3]
    return _annual(c.diff().rolling(_n(n, 2)).var(ddof=1), periods_per_year)


def parkinson(df: pd.DataFrame, n: int = 20, periods_per_year: float = 365) -> pd.Series:
    _, h, lo, _ = _logs(df)
    return _annual(((h - lo) ** 2).rolling(_n(n)).mean() / (4 * LN2), periods_per_year)


def garman_klass(df: pd.DataFrame, n: int = 20, periods_per_year: float = 365) -> pd.Series:
    o, h, lo, c = _logs(df)
    return _annual((0.5 * (h - lo) ** 2 - GK_C * (c - o) ** 2).rolling(_n(n)).mean(), periods_per_year)


def rs_variance(df: pd.DataFrame) -> pd.Series:
    """Rogers-Satchell variance of each bar (drift-free, needs no previous bar)."""
    o, h, lo, c = _logs(df)
    return (h - c) * (h - o) + (lo - c) * (lo - o)


def rogers_satchell(df: pd.DataFrame, n: int = 20, periods_per_year: float = 365) -> pd.Series:
    return _annual(rs_variance(df).rolling(_n(n)).mean(), periods_per_year)


def gkyz(df: pd.DataFrame, n: int = 20, periods_per_year: float = 365) -> pd.Series:
    o, h, lo, c = _logs(df)
    per = (o - c.shift(1)) ** 2 + 0.5 * (h - lo) ** 2 - GK_C * (c - o) ** 2
    return _annual(per.rolling(_n(n)).mean(), periods_per_year)


def yz_k(n: int, alpha: float = 1.34) -> float:
    """Yang-Zhang's weight on open-to-close variance; alpha = 1.34 is the paper's value."""
    n = _n(n, 2)
    return (alpha - 1) / (alpha + (n + 1) / (n - 1))


def yang_zhang(df: pd.DataFrame, n: int = 20, periods_per_year: float = 365, alpha: float = 1.34) -> pd.Series:
    o, _, _, c = _logs(df)
    n = _n(n, 2)
    k = yz_k(n, alpha)
    var_open = (o - c.shift(1)).rolling(n).var(ddof=1)   # overnight: previous close to this open
    var_body = (c - o).rolling(n).var(ddof=1)            # open to close
    var = var_open + k * var_body + (1 - k) * rs_variance(df).rolling(n).mean()
    return _annual(var, periods_per_year)


ESTIMATORS = {"close_to_close": close_to_close, "parkinson": parkinson, "garman_klass": garman_klass,
              "rogers_satchell": rogers_satchell, "gkyz": gkyz, "yang_zhang": yang_zhang}

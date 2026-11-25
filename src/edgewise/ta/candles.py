"""Candlestick anatomy and patterns, as bar-by-bar detectors.

Rules: CreepyStocks "Konstruksi Grafik & Candlestick" (Technical Analysis Module, Part III), read 2026-11-25.
Where the module gives a number it is used as written; where it only says "big" or "small" the number below is
Edgewise's own and is marked so. Note: vault/10-Strategies/Concepts/Candlestick Patterns.md

Every detector is causal: the value at bar t uses bars up to t only, and is True on the LAST bar of the pattern.
A pattern is a description of what happened, not a signal. The module itself asks for a confirming candle and a
level (support, resistance, trend line) before a trade.

Comparisons are written with whole-number multipliers (10 * us <= body, not us <= 0.1 * body) so prices on a tick
grid, such as IDX, compare exactly.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd

from edgewise.ta.indicators import atr

# +1 bullish, -1 bearish, 0 indecision: the module's reading of each pattern
BIAS = {"hammer": 1, "inverted_hammer": 1, "dragonfly_doji": 1, "marubozu_bull": 1, "engulfing_bull": 1, "piercing": 1,
        "tweezer_bottom": 1, "morning_star": 1, "three_white_soldiers": 1,
        "hanging_man": -1, "shooting_star": -1, "gravestone_doji": -1, "marubozu_bear": -1, "engulfing_bear": -1,
        "dark_cloud": -1, "tweezer_top": -1, "evening_star": -1, "three_black_crows": -1,
        "doji": 0, "spinning_top": 0}
BARS = {"engulfing_bull": 2, "engulfing_bear": 2, "piercing": 2, "dark_cloud": 2, "tweezer_bottom": 2, "tweezer_top": 2,
        "morning_star": 3, "evening_star": 3, "three_white_soldiers": 3, "three_black_crows": 3}  # the rest are 1 bar


def parts(df: pd.DataFrame) -> dict[str, pd.Series]:
    """Range, body, upper shadow and lower shadow of every bar (the module's four building blocks)."""
    o, c = df["open"], df["close"]
    top, bot = np.maximum(o, c), np.minimum(o, c)
    return {"rng": df["high"] - df["low"], "body": (c - o).abs(), "us": df["high"] - top, "ls": bot - df["low"],
            "top": top, "bot": bot}


def body_pct(df: pd.DataFrame) -> pd.Series:
    """Body as a percentage of the range (B% = B / R x 100). Above 70 the module calls the candle strong."""
    p = parts(df)
    return 100 * p["body"] / p["rng"].where(p["rng"] > 0)


def shadow_ratio(df: pd.DataFrame) -> pd.Series:
    """Upper shadow / lower shadow. Above 2 = pressure from above, below 0.5 = from below. inf when there is no
    lower shadow, NaN when there is neither."""
    p = parts(df)
    return (p["us"] / p["ls"]).where((p["us"] > 0) | (p["ls"] > 0))


def range_norm(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Range / ATR(n): how big the candle is for this instrument. The module's classes: below 0.5 very small,
    0.5-1 normal, 1-1.5 big, 1.5-2 very big, above 2 an outlier. ATR here is Wilder's (the app's `atr`); the module
    writes it as a simple average of the true range."""
    return (df["high"] - df["low"]) / atr(df, n)


def patterns(df: pd.DataFrame, trend: int = 10) -> dict[str, Callable[[], pd.Series]]:
    """name -> function returning the boolean series. `trend` is the look-back of the trend test: a pattern that
    needs a downtrend requires the close just before it to be below the close `trend` bars earlier (uptrend: above).
    trend=0 switches the test off. The module says "in a clear downtrend" without a number; 10 bars is Edgewise's."""
    p = parts(df)
    o, h, lo, c = df["open"], df["high"], df["low"], df["close"]
    rng, body, us, ls, top, bot = p["rng"], p["body"], p["us"], p["ls"], p["top"], p["bot"]
    bull, bear, mid = c > o, c < o, (o + c) / 2
    yes = pd.Series(True, index=df.index)

    def was(x: pd.Series, k: int = 1) -> pd.Series:  # a condition k bars ago
        return x.shift(k, fill_value=False)

    def down(bars: int) -> pd.Series:  # the trend before a pattern that is `bars` long
        return c.shift(bars) < c.shift(bars + trend) if trend else yes

    def up(bars: int) -> pd.Series:
        return c.shift(bars) > c.shift(bars + trend) if trend else yes

    # Edgewise's number for the module's "big candle": body at least half the range (the module's own figure for the
    # three soldiers) and a range of at least one ATR (its "big" class, range / ATR >= 1.0)
    big = (2 * body >= rng) & (rng >= atr(df, 14))
    long_ls = (body > 0) & (ls >= 2 * body) & (10 * us <= body)   # hammer shape
    long_us = (body > 0) & (us >= 2 * body) & (10 * ls <= body)   # inverted hammer shape
    doji = (rng > 0) & (20 * body <= rng)                          # body at most 5% of the range
    star = 10 * body.shift(1) < 3 * body.shift(2)                  # middle body under 30% of the first body

    def soldiers(sign: int) -> pd.Series:
        ok = (bull if sign > 0 else bear) & (2 * body > rng)
        inside = (o >= o.shift(1)) & (o <= c.shift(1)) if sign > 0 else (o <= o.shift(1)) & (o >= c.shift(1))
        step = ok & inside & ((c > c.shift(1)) if sign > 0 else (c < c.shift(1)))
        return was(ok, 2) & was(step) & step

    return {
        "hammer": lambda: long_ls & down(1),
        "hanging_man": lambda: long_ls & up(1),
        "inverted_hammer": lambda: long_us & (10 * body < 3 * rng) & down(1),
        "shooting_star": lambda: long_us & up(1),
        "marubozu_bull": lambda: bull & (20 * body >= 19 * rng) & (rng >= atr(df, 14)),
        "marubozu_bear": lambda: bear & (20 * body >= 19 * rng) & (rng >= atr(df, 14)),
        "doji": lambda: doji,
        "dragonfly_doji": lambda: doji & (3 * ls >= 2 * rng) & (20 * us <= rng) & down(1),
        "gravestone_doji": lambda: doji & (3 * us >= 2 * rng) & (20 * ls <= rng) & up(1),
        "spinning_top": lambda: ((rng > 0) & ~doji & (10 * body <= 3 * rng) & (10 * us >= 3 * rng)
                                 & (10 * ls >= 3 * rng) & (5 * (us - ls).abs() <= rng)),
        "engulfing_bull": lambda: (was(bear) & bull & (o <= c.shift(1)) & (c >= o.shift(1)) & (body > body.shift(1))
                                   & down(2)),
        "engulfing_bear": lambda: (was(bull) & bear & (o >= c.shift(1)) & (c <= o.shift(1)) & (body > body.shift(1))
                                   & up(2)),
        "piercing": lambda: (was(bear & big) & bull & (o <= lo.shift(1)) & (c > mid.shift(1)) & (c < o.shift(1))
                             & down(2)),
        "dark_cloud": lambda: (was(bull & big) & bear & (o >= h.shift(1)) & (c < mid.shift(1)) & (c > o.shift(1))
                               & up(2)),
        "tweezer_bottom": lambda: (was(bear) & bull & (500 * (lo - lo.shift(1)).abs() <= lo.shift(1))
                                   & (c > c.shift(1)) & down(2)),
        "tweezer_top": lambda: (was(bull) & bear & (500 * (h - h.shift(1)).abs() <= h.shift(1))
                                & (c < c.shift(1)) & up(2)),
        # star: the middle body sits clear of the first body ("real bodies do not overlap"), not the whole candle
        "morning_star": lambda: (was(bear & big, 2) & star & (top.shift(1) < c.shift(2)) & bull & (c > mid.shift(2))
                                 & down(3)),
        "evening_star": lambda: (was(bull & big, 2) & star & (bot.shift(1) > c.shift(2)) & bear & (c < mid.shift(2))
                                 & up(3)),
        "three_white_soldiers": lambda: soldiers(1),
        "three_black_crows": lambda: soldiers(-1),
    }


def candle(df: pd.DataFrame, name: str, trend: int = 10) -> pd.Series:
    """True on the last bar of the named pattern. Names: the keys of BIAS."""
    found = patterns(df, int(trend))
    if name not in found:
        raise ValueError(f"unknown candle pattern '{name}'. Known: {', '.join(sorted(found))}")
    return found[name]().astype(bool)

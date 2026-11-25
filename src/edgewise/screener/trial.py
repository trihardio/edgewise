"""Signals on trial: ideas Edgewise has studied but not earned a vote with yet.

Every candidate the hunt journals also records these flags (true / false). They change nothing: no score, no gate,
no weight. The learning loop (screener/learn.py) resolves each paper plan and reports each trial signal's lift
(avg R when true minus avg R when false) next to the real confirmations, in the lessons note. A signal moves into
`hunter.confirmations` (config/screener.yaml) only by Rassam's decision, once its lift holds over enough cases.

Why on trial and not straight in: most of these showed no edge, or an unstable one, in the historical tests behind
their vault notes (vault/10-Strategies/Market Theories.md lists each one with its numbers). Forward paper results are
the only test that cannot be overfitted.

Each trial is a function (bars, side, context) -> bool, or None when it does not apply (too few bars, wrong market,
missing data). Bars are closed bars only; the last row is the decision bar. `context` carries market-wide series the
hunt fetched once (see `context()`), so a trial never downloads anything itself.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from contextlib import suppress
from typing import Any

import pandas as pd

from edgewise.ta import indicators as ind
from edgewise.ta import library as lib

Trial = Callable[[pd.DataFrame, str, dict[str, Any]], bool | None]
TRIALS: dict[str, Trial] = {}


def trial(name: str) -> Callable[[Trial], Trial]:
    def deco(fn: Trial) -> Trial:
        TRIALS[name] = fn
        return fn
    return deco


def _last(s: pd.Series) -> float:
    v = float(s.iloc[-1]) if len(s) else float("nan")
    return v if math.isfinite(v) else float("nan")


@trial("rsi_extreme")
def _rsi_extreme(df: pd.DataFrame, side: str, ctx: dict[str, Any]) -> bool | None:
    """RSI(14) under 30 for a long, over 70 for a short (learn-stochastic: +19.6 pts OOS on IDX, unstable in-sample)."""
    r = _last(ind.rsi(df["close"], 14))
    if not math.isfinite(r):
        return None
    return r < 30 if side == "long" else r > 70


@trial("stoch_rsi_turn")
def _stoch_rsi_turn(df: pd.DataFrame, side: str, ctx: dict[str, Any]) -> bool | None:
    """StochRSI %K crossed up through 20 on one of the last 2 bars (short: down through 80). No edge in the test."""
    k = lib.stoch_rsi(df["close"])[0]
    if len(k) < 4 or not math.isfinite(float(k.iloc[-3])):
        return None
    level = 20 if side == "long" else 80
    crossed = (k > level) & (k.shift(1) <= level) if side == "long" else (k < level) & (k.shift(1) >= level)
    return bool(crossed.iloc[-2:].any())


@trial("momentum_12_1")
def _momentum_12_1(df: pd.DataFrame, side: str, ctx: dict[str, Any]) -> bool | None:
    """Daily bars only: the return from 252 to 21 bars ago is on the trade's side (Jegadeesh and Titman's 12-1)."""
    c = df["close"]
    if ctx.get("tf") != "1d" or len(c) < 253:
        return None
    mom = float(c.iloc[-22]) / float(c.iloc[-253]) - 1
    return mom > 0 if side == "long" else mom < 0


@trial("high_beta")
def _high_beta(df: pd.DataFrame, side: str, ctx: dict[str, Any]) -> bool | None:
    """Beta above 1 against the market's benchmark over the bars both share (learn-capm H6: in crypto, beta was
    downside leverage but not upside leverage, so a long in a high-beta alt should do worse, not better)."""
    bench = ctx.get("bench_close")
    if bench is None or len(df) < 120:
        return None
    r = pd.concat({"a": df["close"].pct_change(), "b": bench.pct_change()}, axis=1).dropna().iloc[-180:]
    if len(r) < 100 or not r["b"].var() or r["a"].equals(r["b"]):
        return None  # too few shared bars, a flat benchmark, or the benchmark itself
    return bool(r["a"].cov(r["b"]) / r["b"].var() > 1)


def _macro(key: str, sign: int = 1) -> Trial:
    """A market-wide state from quant/macro.py: the same for every candidate of a run, so its lift is read across days.
    All of these showed no forward edge in the historical test (learn-fundamentals); they are here as context on trial."""
    def fn(df: pd.DataFrame, side: str, ctx: dict[str, Any]) -> bool | None:
        v = (ctx.get("macro") or {}).get(key)
        if v is None or (isinstance(v, float) and not math.isfinite(v)):
            return None
        return bool(v) if isinstance(v, bool) else sign * float(v) > 0
    return fn


TRIALS["macro_liquidity_rising"] = _macro("net_liquidity_chg_13w_bn")  # Fed assets minus TGA minus reverse repo, 13 weeks
TRIALS["macro_credit_widening"] = _macro("baa_spread_chg_20d_pp")      # Baa minus 10y spread wider than 20 days ago
TRIALS["macro_dollar_strong"] = _macro("dollar_above_100d")            # broad dollar index above its 100-day average
TRIALS["macro_real_yield_rising"] = _macro("real10y_chg_20d_pp")       # 10y TIPS yield higher than 20 days ago
TRIALS["macro_curve_inverted"] = _macro("inverted_10y3m")              # 10y minus 3m below zero


def context(market: str, tf: str, bench_close: pd.Series | None = None) -> dict[str, Any]:
    """What the trials of one market need, fetched once per hunt. A source that fails leaves its trials out."""
    ctx: dict[str, Any] = {"market": market, "tf": tf, "bench_close": bench_close, "macro": None}
    with suppress(Exception):  # no network, FRED down: the hunt goes on without the macro trials
        from edgewise.quant import macro  # FRED, cached on disk for 12 hours (no key, no AI)
        ctx["macro"] = macro.snapshot()
    return ctx


def flags(df: pd.DataFrame, side: str, ctx: dict[str, Any] | None = None) -> dict[str, bool]:
    """Every trial that applies to this candidate. One broken trial never stops the hunt."""
    out: dict[str, bool] = {}
    for name, fn in TRIALS.items():
        v = None
        with suppress(Exception):  # a trial is an observer: it must not take the scan down
            v = fn(df, side, ctx or {})
        if v is not None:
            out[name] = bool(v)
    return out

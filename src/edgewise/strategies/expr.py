"""Safe expression language for strategy rules.

Examples:  ``close > ema_slow``  ·  ``crosses_above(close, ema(close, 20))``
           ``rsi < 30 and session("london")``  ·  ``sweep_low(3) or fvg_bull(10)``

Only whitelisted names and functions are allowed (no attribute access, no imports, no
arbitrary calls). Everything evaluates to pandas Series aligned to the OHLCV index.
Full reference: docs/strategy-dsl.md
"""

from __future__ import annotations

import ast
import operator
from collections.abc import Callable
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data import binance_budget
from edgewise.data import breadth as br
from edgewise.data import foreign as fo
from edgewise.data import regime as rg
from edgewise.ta import candles as cdl
from edgewise.ta import harmonic as hm
from edgewise.ta import indicators as ind
from edgewise.ta import library as lib
from edgewise.ta import lines as ln
from edgewise.ta import sessions as ses
from edgewise.ta import structure as st
from edgewise.ta import volatility as vol
from edgewise.ta import zones as zn


class ExprError(ValueError):
    pass


def build_functions(df: pd.DataFrame) -> dict[str, Callable[..., Any]]:
    """Function whitelist. Structure/session helpers close over the OHLCV frame."""
    s = lambda v: v if isinstance(v, pd.Series) else pd.Series(v, index=df.index)
    return {
        # indicators
        "sma": lambda x, n: ind.sma(s(x), n),
        "ema": lambda x, n: ind.ema(s(x), n),
        "rsi": lambda x, n=14: ind.rsi(s(x), n),
        "atr": lambda n=14: ind.atr(df, n),
        # range-based volatility, annualised % (ta/volatility.py); ppy = bars per year (365 daily crypto, 242 IDX daily)
        "parkinson_vol": lambda n=20, ppy=365: vol.parkinson(df, int(n), float(ppy)),
        "gk_vol": lambda n=20, ppy=365: vol.garman_klass(df, int(n), float(ppy)),
        "rs_vol": lambda n=20, ppy=365: vol.rogers_satchell(df, int(n), float(ppy)),
        "gkyz_vol": lambda n=20, ppy=365: vol.gkyz(df, int(n), float(ppy)),
        "yz_vol": lambda n=20, ppy=365: vol.yang_zhang(df, int(n), float(ppy)),
        "highest": lambda x, n: ind.highest(s(x), n),
        "lowest": lambda x, n: ind.lowest(s(x), n),
        "bb_upper": lambda x, n=20, k=2.0: ind.bb_upper(s(x), n, k),
        "bb_lower": lambda x, n=20, k=2.0: ind.bb_lower(s(x), n, k),
        "vwap": lambda n=20: ind.rolling_vwap(df, n),
        "crosses_above": lambda a, b: ind.crosses_above(s(a), b),
        "crosses_below": lambda a, b: ind.crosses_below(s(a), b),
        "rising": lambda x, n=1: ind.rising(s(x), n),
        "falling": lambda x, n=1: ind.falling(s(x), n),
        "prev": lambda x, n=1: s(x).shift(int(n)),
        "abs": lambda x: s(x).abs(),
        "min": lambda a, b: np.minimum(s(a), s(b)),
        "max": lambda a, b: np.maximum(s(a), s(b)),
        # structure (ICT / SMC)
        "swing_high": lambda n=3: st.swing_high(df, n),
        "swing_low": lambda n=3: st.swing_low(df, n),
        "bos_up": lambda n=3: st.bos_up(df, n),
        "bos_down": lambda n=3: st.bos_down(df, n),
        "sweep_low": lambda n=3: st.sweep_low(df, n),
        "sweep_high": lambda n=3: st.sweep_high(df, n),
        "fvg_bull": lambda lookback=10: st.fvg_bull(df, lookback),
        "fvg_bear": lambda lookback=10: st.fvg_bear(df, lookback),
        "in_fvg_bull": lambda lookback=20: st.in_fvg_bull(df, lookback),
        "in_fvg_bear": lambda lookback=20: st.in_fvg_bear(df, lookback),
        "discount": lambda n=50: st.discount(df, n),
        "premium": lambda n=50: st.premium(df, n),
        "range_pos": lambda n=50: st.range_position(df, n),
        # zones and levels (ta/zones.py; vault/10-Strategies/Concepts/)
        "in_ob_bull": lambda n=3, lookback=10, max_age=50: zn.in_ob_bull(df, int(n), int(lookback), int(max_age)),
        "in_ob_bear": lambda n=3, lookback=10, max_age=50: zn.in_ob_bear(df, int(n), int(lookback), int(max_age)),
        "breaker_bull": lambda n=3, lookback=10, max_age=50: zn.breaker_bull(df, int(n), int(lookback), int(max_age)),
        "breaker_bear": lambda n=3, lookback=10, max_age=50: zn.breaker_bear(df, int(n), int(lookback), int(max_age)),
        "in_demand": lambda k=1.5, base=3, max_age=100, fresh=1: zn.in_demand(df, k, base, max_age, fresh),
        "in_supply": lambda k=1.5, base=3, max_age=100, fresh=1: zn.in_supply(df, k, base, max_age, fresh),
        "support": lambda n=10, tol=0.15, touches=3: zn.support(df, int(n), tol, int(touches)),
        "resistance": lambda n=10, tol=0.15, touches=3: zn.resistance(df, int(n), tol, int(touches)),
        "near_support": lambda n=10, tol=0.15, touches=3: zn.near_support(df, int(n), tol, int(touches)),
        "near_resistance": lambda n=10, tol=0.15, touches=3: zn.near_resistance(df, int(n), tol, int(touches)),
        "sr_flip_bull": lambda n=10, tol=0.15, touches=3, within=30: zn.sr_flip_bull(df, int(n), tol, int(touches), int(within)),
        "sr_flip_bear": lambda n=10, tol=0.15, touches=3, within=30: zn.sr_flip_bear(df, int(n), tol, int(touches), int(within)),
        "breakout_retest_bull": lambda n=3, tol=0.25, within=50: zn.breakout_retest_bull(df, int(n), tol, int(within)),
        "breakout_retest_bear": lambda n=3, tol=0.25, within=50: zn.breakout_retest_bear(df, int(n), tol, int(within)),
        "cisd_bull": lambda min_run=1: zn.cisd_bull(df, int(min_run)),
        "cisd_bear": lambda min_run=1: zn.cisd_bear(df, int(min_run)),
        "fib_retrace": lambda n=5, direction="up": zn.fib_retrace(df, int(n), direction),
        "in_fib_zone": lambda lo, hi, n=5, direction="up": zn.in_fib_zone(df, lo, hi, int(n), direction),
        "golden_zone": lambda n=5, direction="up": zn.golden_zone(df, int(n), direction),
        "fib75": lambda n=5, direction="up", width=0.025: zn.fib75(df, int(n), direction, width),
        "poi_bull": lambda n=3, sweep=0: zn.poi_bull(df, int(n), int(sweep)),
        "poi_bear": lambda n=3, sweep=0: zn.poi_bear(df, int(n), int(sweep)),
        "aoi_bull": lambda n=20, tol=0.5, touches=4: zn.aoi_bull(df, int(n), tol, int(touches)),
        "aoi_bear": lambda n=20, tol=0.5, touches=4: zn.aoi_bear(df, int(n), tol, int(touches)),
        # candlesticks and trend lines (ta/candles.py, ta/lines.py; Concepts/Candlestick Patterns, Trend Line)
        "candle": lambda name, trend=10: cdl.candle(df, name, int(trend)),
        "body_pct": lambda: cdl.body_pct(df),
        "shadow_ratio": lambda: cdl.shadow_ratio(df),
        "range_norm": lambda n=14: cdl.range_norm(df, int(n)),
        "trendline": lambda side="up", n=5: ln.trendline(df, side, int(n)),
        # harmonic and AB=CD completion zones on confirmed swings (ta/harmonic.py; Concepts/Harmonic Patterns)
        "harmonic_zone": lambda side="bull", n=5: hm.harmonic_zone(df, side, int(n)),
        "abcd": lambda side="bull", n=5: hm.abcd(df, side, int(n)),
        # trend (library)
        "wma": lambda x, n: lib.wma(s(x), int(n)),
        "hma": lambda x, n: lib.hma(s(x), int(n)),
        "dema": lambda x, n: lib.dema(s(x), int(n)),
        "tema": lambda x, n: lib.tema(s(x), int(n)),
        "macd": lambda x, f=12, sl=26, sg=9: lib.macd(s(x), f, sl, sg)[0],
        "macd_signal": lambda x, f=12, sl=26, sg=9: lib.macd(s(x), f, sl, sg)[1],
        "macd_hist": lambda x, f=12, sl=26, sg=9: lib.macd(s(x), f, sl, sg)[2],
        "adx": lambda n=14: lib.adx(df, int(n))[0],
        "plus_di": lambda n=14: lib.adx(df, int(n))[1],
        "minus_di": lambda n=14: lib.adx(df, int(n))[2],
        "supertrend": lambda n=10, m=3.0: lib.supertrend(df, int(n), m)[0],
        "supertrend_dir": lambda n=10, m=3.0: lib.supertrend(df, int(n), m)[1],
        "tenkan": lambda t=9, k=26, sb=52: lib.ichimoku(df, t, k, sb)["tenkan"],
        "kijun": lambda t=9, k=26, sb=52: lib.ichimoku(df, t, k, sb)["kijun"],
        "senkou_a": lambda t=9, k=26, sb=52: lib.ichimoku(df, t, k, sb)["senkou_a"],
        "senkou_b": lambda t=9, k=26, sb=52: lib.ichimoku(df, t, k, sb)["senkou_b"],
        "donchian_upper": lambda n=20: lib.donchian(df, int(n))[0],
        "donchian_lower": lambda n=20: lib.donchian(df, int(n))[1],
        "donchian_mid": lambda n=20: lib.donchian(df, int(n))[2],
        "linreg_slope": lambda x, n=20: lib.linreg_slope(s(x), int(n)),
        # momentum
        "stoch_k": lambda k=14, d=3, sm=3: lib.stoch(df, int(k), int(d), int(sm))[0],
        "stoch_d": lambda k=14, d=3, sm=3: lib.stoch(df, int(k), int(d), int(sm))[1],
        "stoch_rsi_k": lambda x, rn=14, sn=14, k=3, d=3: lib.stoch_rsi(s(x), int(rn), int(sn), int(k), int(d))[0],
        "stoch_rsi_d": lambda x, rn=14, sn=14, k=3, d=3: lib.stoch_rsi(s(x), int(rn), int(sn), int(k), int(d))[1],
        "cci": lambda n=20: lib.cci(df, int(n)),
        "williams_r": lambda n=14: lib.williams_r(df, int(n)),
        "roc": lambda x, n=10: lib.roc(s(x), int(n)),
        # volatility
        "keltner_upper": lambda n=20, m=2.0: lib.keltner(df, int(n), m)[0],
        "keltner_lower": lambda n=20, m=2.0: lib.keltner(df, int(n), m)[1],
        "hist_vol": lambda x, n=20, ppy=365: lib.hist_vol(s(x), int(n), int(ppy)),
        "bb_width": lambda x, n=20, k=2.0: lib.bb_width(s(x), int(n), k),
        "squeeze": lambda n=20: lib.squeeze_on(df, int(n)),
        # volume / flow (delta & cvd are OHLCV estimates until trade data lands)
        "obv": lambda: lib.obv(df),
        "mfi": lambda n=14: lib.mfi(df, int(n)),
        "cmf": lambda n=20: lib.cmf(df, int(n)),
        "avwap": lambda anchor="D": lib.anchored_vwap(df, anchor),
        "rvol": lambda n=20: lib.rel_volume(df, int(n)),
        "bar_delta": lambda: lib.bar_delta(df),
        "cvd": lambda n=0: lib.cvd(df, int(n) or None),
        "poc": lambda n=100, bins=30: lib.poc(df, int(n), int(bins)),
        "vah": lambda n=100, bins=30, pct=70: lib.vah(df, int(n), int(bins), float(pct)),
        "val": lambda n=100, bins=30, pct=70: lib.val(df, int(n), int(bins), float(pct)),
        # levels: liquidity, pivots, fibonacci
        "pdh": lambda: lib.prior_period(df, "D")["high"],
        "pdl": lambda: lib.prior_period(df, "D")["low"],
        "pdc": lambda: lib.prior_period(df, "D")["close"],
        "pwh": lambda: lib.prior_period(df, "W")["high"],
        "pwl": lambda: lib.prior_period(df, "W")["low"],
        "pivot": lambda name="p", period="D": lib.pivots_classic(df, period)[name],
        "fib": lambda level, n=100, direction="up": lib.fib_level(df, level, int(n), direction),
        "fib_ext": lambda level, n=100, direction="up": lib.fib_ext(df, level, int(n), direction),
        "equal_highs": lambda n=3, tol=0.1: lib.equal_highs(df, int(n), tol),
        "equal_lows": lambda n=3, tol=0.1: lib.equal_lows(df, int(n), tol),
        # statistics
        "zscore": lambda x, n=20: lib.zscore(s(x), int(n)),
        "pct_rank": lambda x, n=100: lib.percent_rank(s(x), int(n)),
        "efficiency": lambda x, n=10: lib.efficiency_ratio(s(x), int(n)),
        "vratio": lambda x, q=5, n=250: lib.variance_ratio(s(x), int(q), int(n)),
        "autocorr": lambda x, n=60, lag=1: lib.autocorr(s(x), int(n), int(lag)),
        "hurst": lambda x, n=250, max_lag=100: lib.hurst(s(x), int(n), int(max_lag)),
        "half_life": lambda x, n=100: lib.half_life(s(x), int(n)),
        "ha_close": lambda: lib.heikin_ashi_close(df),
        # time
        "session": lambda name: ses.session(df.index, name),
        "hour": lambda tz="UTC": pd.Series(_local(df.index, tz).hour, index=df.index),
        "weekday": lambda tz="UTC": pd.Series(_local(df.index, tz).weekday, index=df.index),
        "day_high": lambda tz="UTC": lib.day_extreme(df, "high", tz),
        "day_low": lambda tz="UTC": lib.day_extreme(df, "low", tz),
        # market context: share (0 to 1) of the market's stocks above their own n-day average (data/breadth.py)
        "breadth": lambda n=50, market="idx": br.for_bars(df, int(n), str(market)),
        # market regime from the index's SMA50/SMA200 (data/regime.py, D-188): +1 bull, 0 mixed, -1 bear
        "regime": lambda market="idx": rg.for_bars(df, str(market)),
        # per-stock context (IDX): foreign net buy over n sessions as a fraction of traded value, and the number of
        # those sessions with foreign net buying (data/foreign.py; exchange data from 2021-11-23)
        "foreign_net": lambda n=20: fo.for_bars(df, "share", int(n)),
        "foreign_buy_days": lambda n=20: fo.for_bars(df, "days", int(n)),
        # crypto market factor (crypto strategy lab, 2026-11-28): `expr` evaluated on Binance BTCUSDT bars of this
        # frame's bar size, read at each bar's close. Alt filter: btc("close > sma(close, 200)"). See _btc below.
        "btc": lambda expr: _btc(df, str(expr)),
        # crypto strategies round 2 (2026-11-28): cross-sectional rank among peer coins and perp funding. See below.
        "xrank": lambda expr: _xrank(df, str(expr)),
        "funding": lambda n=7: _funding(df, float(n)),
        "taker": lambda n=1: _taker(df, int(n)),
        # crypto round 7 (2026-12-05): the perp's premium over its index, and days since the coin's spot listing
        "basis": lambda n=1: _basis(df, float(n)),
        "listing_age": lambda: _listing_age(df),
        # crypto round 10 (2026-12-07): the bar after which a Binance delisting notice for this coin can first be traded
        "delisting_notice": lambda: _delisting_notice(df),
        "notice_atr": lambda n=24: _notice_atr(df, int(n)),
    }


def _local(index: pd.DatetimeIndex, tz: str) -> pd.DatetimeIndex:
    idx = index if index.tz is not None else index.tz_localize("UTC")
    return idx.tz_convert(tz)


# ── btc(): the BTC market factor for crypto strategies (crypto strategy lab, 2026-11-28) ──────────────────────
_BTC_TF = {pd.Timedelta("15min"): "15m", pd.Timedelta("1h"): "1h", pd.Timedelta("4h"): "4h", pd.Timedelta("1D"): "1d"}
# earliest bars asked for (Binance BTCUSDT spot starts 2017-08-17); one fixed start per bar size shares one cache file
_BTC_FLOOR = {"15m": "2024-06-01", "1h": "2024-01-01", "4h": "2017-08-01", "1d": "2017-08-01"}
_BTC_MEMO: dict[tuple[str, str, str | None], tuple[pd.DataFrame, float]] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    """Binance spot BTCUSDT bars, kept per process (a batch asks once per coin). An open window (end None, live
    use) is reloaded after 10 minutes."""
    import time

    from edgewise.data.market import load_ohlcv

    hit = _BTC_MEMO.get((tf, start, end))
    if hit and (end or time.monotonic() - hit[1] < 600):
        return hit[0]
    ref = load_ohlcv("BINANCE:BTCUSDT", tf, start, end)
    _BTC_MEMO[(tf, start, end)] = (ref, time.monotonic())
    return ref


def _btc(df: pd.DataFrame, expr: str) -> pd.Series:
    """`expr` on BTCUSDT bars of the same size, aligned so bar t reads the BTC bar stamped at or before t: that bar
    has closed by the time bar t closes (no lookahead). BTCUSDT itself reads its own bars; synthetic or unnamed bars
    (tests, demos) read an offline BTC path fixed from their first bar. NaN (a rule reads false) before BTC has data."""
    if len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    tf = _BTC_TF.get(step)
    if tf is None:
        raise ExprError(f"btc() needs 15m, 1h, 4h or 1d bars, not {step}")
    sym = str(df.attrs.get("symbol") or "").upper()
    if sym == "BINANCE:BTCUSDT":
        ref = df
    elif not sym or sym.startswith("SYNTH:"):
        from edgewise.data.market import synthetic

        # shortcut: 20,000 offline bars cover the tests and demos; a longer synthetic frame reads the last value
        ref = synthetic("BTCUSDT", tf, n=20_000, start=str(df.index[0]))
    else:
        first = df.index[0] - 400 * step  # warm-up for a 200-bar average
        floor = pd.Timestamp(_BTC_FLOOR[tf], tz="UTC")
        start = (floor if first >= floor else first.normalize()).strftime("%Y-%m-%d")
        close = df.index[-1] + step  # the last bar's close; the window ends on that day (exclusive), or the next
        end = close.normalize() + (pd.Timedelta(0) if close == close.normalize() else pd.Timedelta("1D"))
        ref = _btc_bars(tf, start, None if end > pd.Timestamp.now(tz="UTC") else end.strftime("%Y-%m-%d"))
    val = Evaluator(ref).eval(expr)
    val = val if isinstance(val, pd.Series) else pd.Series(val, index=ref.index)
    return val.reindex(df.index, method="ffill")


# ── xrank() and funding(): crypto strategies round 2 (2026-11-28) ────────────────────────────────────────────
# xrank(expr): rank (1 = highest) of `expr` for this coin among peer coins at the same bar close, for cross-sectional
# momentum (Liu, Tsyvinski and Wu 2022). Peers: today's Binance top 40 for live use (`_peer_set`); a research harness
# may patch `_peer_set` to return a point-in-time membership {"YYYY-MM": [symbols]}, and then a coin outside that
# month's list reads NaN. Each peer's value is the one on its bar with the same stamp (same bar size, closed at the
# same time): a peer with no such bar is left out, never read from a later bar.
_XR_MEMO: dict[tuple[str, str, str, str, str | None], tuple[pd.Series, float]] = {}


def _peer_set(df: pd.DataFrame, tf: str) -> list[str] | dict[str, list[str]]:
    from edgewise.data import crypto_universe

    return [r["symbol"] for r in crypto_universe.top(40)]


def _peer_bars(symbol: str, tf: str, start: str, end: str | None) -> pd.DataFrame | None:
    from edgewise.data.market import load_ohlcv

    try:
        return load_ohlcv(symbol, tf, start, end)
    except Exception:  # noqa: BLE001 - a peer that cannot load is left out of the ranking, it must not stop the coin
        return None


def _window(df: pd.DataFrame) -> tuple[pd.Timedelta, str, str | None]:
    """(bar step, start, end) of the context window btc() also uses: 400 bars of warm-up, end = the last close."""
    step = pd.Series(df.index).diff().median()
    start = (df.index[0] - 400 * step).normalize().strftime("%Y-%m-%d")
    close = df.index[-1] + step
    end = close.normalize() + (pd.Timedelta(0) if close == close.normalize() else pd.Timedelta("1D"))
    return step, start, None if end > pd.Timestamp.now(tz="UTC") else end.strftime("%Y-%m-%d")


def _xrank(df: pd.DataFrame, expr: str) -> pd.Series:
    import time

    if len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    tf = _BTC_TF.get(step)
    if tf is None:
        raise ExprError(f"xrank() needs 15m, 1h, 4h or 1d bars, not {step}")
    sym = str(df.attrs.get("symbol") or "").upper()
    own = Evaluator(df).eval(expr)
    own = own if isinstance(own, pd.Series) else pd.Series(own, index=df.index)
    members: dict[str, list[str]] | None = None
    if not sym or sym.startswith("SYNTH:"):
        from edgewise.data.market import synthetic

        # shortcut: 5 offline peers of 20,000 bars for tests and demos, fixed from the frame's first bar
        peers = {f"SYNTH:P{i}": synthetic(f"P{i}", tf, n=20_000, start=str(df.index[0])) for i in range(5)}
        vals = {p: Evaluator(b).eval(expr) for p, b in peers.items()}
    else:
        got = _peer_set(df, tf)
        members = got if isinstance(got, dict) else None
        names = sorted({s for v in got.values() for s in v} if members else set(got)) if got else []
        _, start, end = _window(df)
        vals = {}
        for p in names:
            if p.upper() == sym:
                continue
            key = (p, tf, expr, start, end)
            hit = _XR_MEMO.get(key)
            if hit and (end or time.monotonic() - hit[1] < 600):
                vals[p] = hit[0]
                continue
            bars = _peer_bars(p, tf, start, end)
            if bars is None or bars.empty:
                continue
            v = Evaluator(bars).eval(expr)
            v = v if isinstance(v, pd.Series) else pd.Series(v, index=bars.index)
            _XR_MEMO[key] = (v, time.monotonic())
            vals[p] = v
    mat = pd.DataFrame({p: v.reindex(df.index) for p, v in vals.items()}, index=df.index)
    if members is not None:
        month = df.index.strftime("%Y-%m")
        mem = {m: set(v) for m, v in members.items()}
        mat = mat.where(np.array([[p in mem.get(m, ()) for p in mat.columns] for m in month], dtype=bool)
                        if len(mat.columns) else mat)
        own = own.where([sym in mem.get(m, ()) for m in month])
    rank = 1 + mat.gt(own.astype(float), axis=0).sum(axis=1).astype(float)  # NaN peers compare False: left out
    return rank.where(own.notna())


# funding(n): mean funding rate of the coin's Binance USDT-M perpetual over the last n days, in % per 8 hours (total
# paid by a long over the window / (3 n)), read at each bar's close from settlements stamped strictly before that close.
# NaN when the coin has no perp history yet (a rule reads false; write filters as `not (...)` to let those through).
_FUND_MEMO: dict[tuple[str, str, str | None], tuple[pd.Series | None, float]] = {}
FAPI_FUNDING = "https://fapi.binance.com/fapi/v1/fundingRate"


def _funding_rates(symbol: str, start: str, end: str | None) -> pd.Series | None:
    """Settlements (rate as a fraction, indexed by settlement time UTC) of the coin's USDT-M perp, from Binance's
    public API (no key). BINANCE:PEPEUSDT reads 1000PEPEUSDT; a `.P` symbol reads itself. None: no perp."""
    import json
    import urllib.error
    import urllib.request

    base = symbol.partition(":")[2].removesuffix(".P").removesuffix("USDT")
    t1 = int(pd.Timestamp(end, tz="UTC").timestamp() * 1000) if end else None
    for perp in (f"{base}USDT", f"1000{base}USDT", f"1000000{base}USDT", f"1M{base}USDT"):
        rows: list[tuple[int, float]] = []
        since = int(pd.Timestamp(start, tz="UTC").timestamp() * 1000)
        try:
            while True:
                url = f"{FAPI_FUNDING}?symbol={perp}&startTime={since}&limit=1000" + (f"&endTime={t1}" if t1 else "")
                with binance_budget.urlopen(urllib.request.Request(url, headers={"User-Agent": "edgewise/0.1"}),
                                            timeout=20) as r:
                    got = json.loads(r.read().decode("utf-8"))
                rows += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in got]
                if len(got) < 1000:
                    break
                since = rows[-1][0] + 1
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, binance_budget.Busy):
            rows = []
        if rows:
            s = pd.Series([r for _, r in rows], index=pd.to_datetime([t for t, _ in rows], unit="ms", utc=True))
            return s[~s.index.duplicated()].sort_index()
    return None


def _taker(df: pd.DataFrame, n: int) -> pd.Series:
    """Share of the volume of the last `n` bars that was bought at market (0 to 1; 0.5 = balanced). Binance perpetuals
    only: other bars carry no such figure, so it is NaN there and a rule that needs it is never true."""
    if "taker" in df:
        share = df["taker"]
    elif not (sym := str(df.attrs.get("symbol") or "").upper()) or sym.startswith("SYNTH:"):
        # shortcut: tests and demos have no order flow, so the close's place in its bar stands in for it
        share = (df["close"] - df["low"]) / (df["high"] - df["low"]).where(df["high"] > df["low"])
    else:
        return pd.Series(np.nan, index=df.index)
    vol = df["volume"].where(share.notna())
    return (share * vol).rolling(n).sum() / vol.rolling(n).sum().where(lambda x: x > 0)


def _funding(df: pd.DataFrame, n: float) -> pd.Series:
    import time

    if len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    sym = str(df.attrs.get("symbol") or "").upper()
    if not sym or sym.startswith("SYNTH:"):
        # shortcut: an offline funding path for tests and demos, fixed from the frame's first bar
        t = pd.date_range(df.index[0].floor("8h"), periods=20_000, freq="8h")  # fixed length: a prefix never changes
        rng = np.random.default_rng(int(df.index[0].timestamp()) % 2**32)
        rates = pd.Series(0.0001 + 0.0003 * np.sin(np.arange(len(t)) / 30) + 0.0001 * rng.standard_normal(len(t)), index=t)
    else:
        _, start, end = _window(df)
        hit = _FUND_MEMO.get((sym, start, end))
        if hit and (end or time.monotonic() - hit[1] < 600):
            rates = hit[0]
        else:
            rates = _funding_rates(sym, start, end)
            _FUND_MEMO[(sym, start, end)] = (rates, time.monotonic())
        if rates is None or rates.empty:
            return pd.Series(np.nan, index=df.index)
    cum = rates.cumsum()
    close = df.index + step
    # settlements strictly before each close: searchsorted 'left' counts those stamped < close
    k = np.searchsorted(rates.index.values, close.values, side="left")
    k0 = np.searchsorted(rates.index.values, (close - pd.Timedelta(days=n)).values, side="left")
    c = np.concatenate([[0.0], cum.to_numpy()])
    total = c[k] - c[k0]
    out = pd.Series(100 * total / (3 * n), index=df.index)
    first = rates.index[0]
    return out.where(close - pd.Timedelta(days=n) >= first)  # a window that starts before the perp listed: NaN


# basis(n) (crypto round 7, 2026-12-05): mean of the hourly premium-index closes of the coin's Binance USDT-M perp (the
# perp's premium over its index, in %) over the hours that closed inside (bar close - n days, bar close]. Flat hours
# (high = low: no samples, a halted or delisted perp) are skipped. basis(1 / 24) = the last closed hour. NaN with no
# perp, or while the window starts before the perp's first premium hour. Research twin and check:
# scripts/research/crypto_round7/basis/lib.py `basis_series`, test_basis.py.
_PREM_MEMO: dict[tuple[str, str, str | None], tuple[pd.Series | None, float]] = {}
FAPI_PREMIUM = "https://fapi.binance.com/fapi/v1/premiumIndexKlines"


def _premium_closes(symbol: str, start: str, end: str | None) -> pd.Series | None:
    """Hourly premium-index closes (a fraction, indexed by the hour's open time UTC) of the coin's USDT-M perp from
    Binance's public API (no key), flat hours dropped. Symbols map to perps as in funding(). None: no perp."""
    import json
    import urllib.error
    import urllib.request

    base = symbol.partition(":")[2].removesuffix(".P").removesuffix("USDT")
    t1 = int(pd.Timestamp(end, tz="UTC").timestamp() * 1000) if end else None
    for perp in (f"{base}USDT", f"1000{base}USDT", f"1000000{base}USDT", f"1M{base}USDT"):
        rows: list[tuple[int, float, float, float]] = []
        since = int(pd.Timestamp(start, tz="UTC").timestamp() * 1000)
        try:
            while True:
                url = (f"{FAPI_PREMIUM}?symbol={perp}&interval=1h&startTime={since}&limit=1500"
                       + (f"&endTime={t1}" if t1 else ""))
                with binance_budget.urlopen(urllib.request.Request(url, headers={"User-Agent": "edgewise/0.1"}),
                                            timeout=20) as r:
                    got = json.loads(r.read().decode("utf-8"))
                rows += [(int(k[0]), float(k[2]), float(k[3]), float(k[4])) for k in got]
                if len(got) < 1500:
                    break
                since = rows[-1][0] + 1
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError, binance_budget.Busy):
            rows = []
        if rows:
            t, hi, lo, c = zip(*rows, strict=True)
            s = pd.Series(c, index=pd.to_datetime(t, unit="ms", utc=True))[np.asarray(hi) > np.asarray(lo)]
            return s[~s.index.duplicated()].sort_index()
    return None


def _basis(df: pd.DataFrame, n: float) -> pd.Series:
    import time

    if len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    sym = str(df.attrs.get("symbol") or "").upper()
    if not sym or sym.startswith("SYNTH:"):
        # shortcut: an offline premium path for tests and demos, fixed from the frame's first bar
        t = pd.date_range(df.index[0].floor("1h"), periods=60_000, freq="1h")  # fixed length: a prefix never changes
        rng = np.random.default_rng(int(df.index[0].timestamp()) % 2**32)
        prem = pd.Series(0.0003 * np.sin(np.arange(len(t)) / 200) + 0.0005 * rng.standard_normal(len(t)), index=t)
    else:
        _, start, end = _window(df)
        hit = _PREM_MEMO.get((sym, start, end))
        if hit and (end or time.monotonic() - hit[1] < 600):
            prem = hit[0]
        else:
            prem = _premium_closes(sym, start, end)
            _PREM_MEMO[(sym, start, end)] = (prem, time.monotonic())
        if prem is None or prem.empty:
            return pd.Series(np.nan, index=df.index)
    close = df.index + step
    ct = (prem.index + pd.Timedelta("1h")).values  # each hour's close
    cum = np.concatenate([[0.0], np.cumsum(prem.to_numpy())])
    hi = np.searchsorted(ct, close.values, side="right")  # hours closed at or before the bar's close
    lo = np.searchsorted(ct, (close - pd.Timedelta(days=n)).values, side="right")
    cnt = hi - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        out = pd.Series(100 * (cum[hi] - cum[lo]) / np.where(cnt > 0, cnt, np.nan), index=df.index)
    return out.where(close - pd.Timedelta(days=n) >= prem.index[0])


# listing_age() (crypto round 7, 2026-12-05): whole days from the first Binance spot daily bar of the coin to this bar's
# day (0 on that day), NaN before it or with no spot pair. A perp (`.P`, `1000PEPE`) reads its coin's spot pair.
# Source: the pair's first daily kline (`api/v3/klines`, public), read once a day per coin. Research twin:
# scripts/research/crypto_round7/listing/lib.py `install_listing_age`, which also restarted the count after a gap of
# more than 2 days. The edge critic found those restarts were halts and token swaps on old coins (BNX, STRAX, FTT, CVC;
# 15 gaps in the spot archive, only LUNA 2.0 a new token), so after the holdout look the count runs from the first
# spot bar only.
_LISTINGS: dict[str, tuple[np.ndarray | None, float]] = {}
SPOT_KLINES = "https://api.binance.com/api/v3/klines"


def _spot_start(symbol: str) -> np.ndarray | None:
    """[the day (datetime64[ns], UTC) of the first daily bar of the coin's spot USDT pair]. None: no pair."""
    import json
    import time
    import urllib.error
    import urllib.request

    name = symbol.partition(":")[2].removesuffix(".P").removesuffix("USDT")
    # The perp's own name is asked first: four spot pairs carry the prefix themselves (1000SATS, 1000CAT, 1000CHEEMS,
    # 1MBABYDOGE), and stripping it first hid them from listing_age() (crypto round 11, 2026-12-08).
    bases = [name]
    for prefix in ("1000000", "1000", "1M"):
        if name.startswith(prefix) and len(name) > len(prefix):
            bases.append(name.removeprefix(prefix))
            break
    out = None
    for base in bases:
        pair = f"{base}USDT"
        hit = _LISTINGS.get(pair)
        if hit and time.monotonic() - hit[1] < 86_400:
            out = hit[0]
        else:
            try:
                url = f"{SPOT_KLINES}?symbol={pair}&interval=1d&startTime=0&limit=1"
                req = urllib.request.Request(url, headers={"User-Agent": "edgewise/0.1"})
                with binance_budget.urlopen(req, timeout=20) as r:
                    days = [int(k[0]) for k in json.loads(r.read().decode("utf-8"))]
            except urllib.error.HTTPError as e:  # 400: Binance has no such spot pair, an answer worth keeping
                if e.code != 400:
                    continue  # not kept: the next read asks again; the other name may already be known
                days = []
            except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError, binance_budget.Busy):
                continue  # not kept, as above
            out = (np.asarray(days[:1], dtype="int64") * 1_000_000).astype("datetime64[ns]") if days else None  # ms to ns
            _LISTINGS[pair] = (out, time.monotonic())
        if out is not None:
            break
    return out


def _listing_age(df: pd.DataFrame) -> pd.Series:
    sym = str(df.attrs.get("symbol") or "").upper()
    if len(df) == 0:
        return pd.Series(np.nan, index=df.index)
    # shortcut: tests and demos have no listing, so the frame's first bar stands in for it
    starts = (np.asarray([df.index[0].normalize().tz_localize(None)], dtype="datetime64[ns]")
              if not sym or sym.startswith("SYNTH:") else _spot_start(sym))
    if starts is None or not len(starts):
        return pd.Series(np.nan, index=df.index)
    day = df.index.normalize()
    day = (day.tz_convert("UTC").tz_localize(None) if day.tz is not None else day).values.astype("datetime64[ns]")
    k = np.searchsorted(starts, day, side="right") - 1  # the listing each day falls in
    age = (day - starts[np.clip(k, 0, None)]) / np.timedelta64(1, "D")
    return pd.Series(np.where(k >= 0, age, np.nan), index=df.index)


# delisting_notice() (crypto round 10, 2026-12-07): True on the one bar whose close is the first bar close at least
# NOTICE_DELAY after Binance announced it will delist this coin (spot or USDT-M perp; data/binance_notices.py), so the
# next bar's open is the research entry: "the first 1h bar that starts at least 5 minutes after the announcement"
# (scripts/research/crypto_round10/event_shorts/events.py `entry_hour`). Binance perps only, as tested. False without
# a notice, on other venues, and when the notices cannot be read.
NOTICE_DELAY = 300  # seconds


def _notice_times(symbol: str) -> list[float]:
    """When Binance announced a delisting of this Binance perp's coin (UTC seconds). Tests replace this."""
    venue, _, pair = symbol.partition(":")
    if venue != "BINANCE" or not pair.endswith("USDT.P"):
        return []
    from edgewise.data import binance_notices
    contract, d = pair.removesuffix(".P"), binance_notices.delistings()
    return sorted(set(d.get(contract, []) + d.get(binance_notices.coin(contract), [])))  # its own notice + its coin's


def _notice_bars(df: pd.DataFrame) -> list[tuple[int, int]]:
    """[(signal bar, bars closed when the notice came)] for each delisting notice of this frame's coin."""
    times = _notice_times(str(df.attrs.get("symbol") or "").upper()) if len(df) > 1 else []
    if not times:
        return []
    opens = df.index.as_unit("ns").asi8 / 1e9
    step = float(np.median(np.diff(opens)))
    out = []
    for t in times:
        i = int(np.searchsorted(opens, t + NOTICE_DELAY, side="left")) - 1  # the last bar that opened before then
        if i >= 0 and t + NOTICE_DELAY <= opens[i] + step:  # and closes at or after it: a gap in the bars is no signal
            out.append((i, int(np.searchsorted(opens, t - step, side="right"))))
    return out


def _delisting_notice(df: pd.DataFrame) -> pd.Series:
    out = np.zeros(len(df), dtype=bool)
    out[[i for i, _ in _notice_bars(df)]] = True
    return pd.Series(out, index=df.index)


def _notice_atr(df: pd.DataFrame, n: int) -> pd.Series:
    """On a delisting_notice() bar: the mean true range of the n bars that had closed when the notice came, so the
    notice's own bar never widens the stop (research `lib.Coin.atr24`). NaN on every other bar and with too few bars."""
    out = np.full(len(df), np.nan)
    hits = _notice_bars(df)
    if hits:
        tr = ind.true_range(df).to_numpy(float)
        for i, j in hits:
            if j > n:  # n bars and the close before the first of them
                out[i] = tr[j - n:j].mean()
    return pd.Series(out, index=df.index)


_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow}
_CMP = {ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Lt: operator.lt, ast.LtE: operator.le,
        ast.Eq: operator.eq, ast.NotEq: operator.ne}


def _as_bool(v: Any, index: pd.Index) -> pd.Series:
    if isinstance(v, pd.Series):
        return v.fillna(False).astype(bool)
    return pd.Series(bool(v), index=index)


class Evaluator:
    def __init__(self, df: pd.DataFrame, variables: dict[str, Any] | None = None):
        self.df = df
        self.vars: dict[str, Any] = {c: df[c] for c in ("open", "high", "low", "close", "volume") if c in df}
        self.vars.update({"true": True, "false": False})
        self.vars.update(variables or {})
        self.funcs = build_functions(df)

    def eval(self, expr: str) -> Any:
        try:
            tree = ast.parse(str(expr).strip(), mode="eval")
        except SyntaxError as e:
            raise ExprError(f"syntax error in '{expr}': {e.msg}") from None
        return self._node(tree.body, expr)

    def eval_bool(self, expr: str) -> pd.Series:
        return _as_bool(self.eval(expr), self.df.index)

    def names_used(self, expr: str) -> tuple[set[str], set[str]]:
        tree = ast.parse(str(expr).strip(), mode="eval")
        names, calls = set(), set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls.add(node.func.id)
            elif isinstance(node, ast.Name):
                names.add(node.id)
        return names - calls, calls

    # ── node walker ──────────────────────────────────────────
    def _node(self, n: ast.AST, src: str) -> Any:
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float, str, bool)):
            return n.value
        if isinstance(n, ast.Name):
            if n.id in self.vars:
                return self.vars[n.id]
            raise ExprError(f"unknown name '{n.id}' in '{src}'. Define it under indicators:")
        if isinstance(n, ast.BoolOp):
            vals = [_as_bool(self._node(v, src), self.df.index) for v in n.values]
            out = vals[0]
            for v in vals[1:]:
                out = (out & v) if isinstance(n.op, ast.And) else (out | v)
            return out
        if isinstance(n, ast.UnaryOp):
            v = self._node(n.operand, src)
            if isinstance(n.op, ast.Not):
                return ~_as_bool(v, self.df.index)
            if isinstance(n.op, ast.USub):
                return -v
            if isinstance(n.op, ast.UAdd):
                return v
        if isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            return _BIN[type(n.op)](self._node(n.left, src), self._node(n.right, src))
        if isinstance(n, ast.Compare):
            left = self._node(n.left, src)
            out = None
            for op, comp in zip(n.ops, n.comparators):
                if type(op) not in _CMP:
                    raise ExprError(f"operator not allowed in '{src}'")
                right = self._node(comp, src)
                res = _as_bool(_CMP[type(op)](left, right), self.df.index)
                out = res if out is None else (out & res)
                left = right
            return out
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            fn = self.funcs.get(n.func.id)
            if fn is None:
                raise ExprError(f"unknown function '{n.func.id}()' in '{src}'. See docs/strategy-dsl.md")
            args = [self._node(a, src) for a in n.args]
            kwargs = {k.arg: self._node(k.value, src) for k in n.keywords if k.arg}
            try:
                return fn(*args, **kwargs)
            except ExprError:
                raise
            except Exception as e:  # noqa: BLE001
                raise ExprError(f"{n.func.id}() failed in '{src}': {e}") from None
        raise ExprError(f"'{ast.dump(n)[:40]}…' is not allowed in '{src}'")

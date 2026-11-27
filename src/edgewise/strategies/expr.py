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

from edgewise.data import breadth as br
from edgewise.data import foreign as fo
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
        "ha_close": lambda: lib.heikin_ashi_close(df),
        # time
        "session": lambda name: ses.session(df.index, name),
        "hour": lambda tz="UTC": pd.Series(_local(df.index, tz).hour, index=df.index),
        "weekday": lambda tz="UTC": pd.Series(_local(df.index, tz).weekday, index=df.index),
        "day_high": lambda tz="UTC": lib.day_extreme(df, "high", tz),
        "day_low": lambda tz="UTC": lib.day_extreme(df, "low", tz),
        # market context: share (0 to 1) of the market's stocks above their own n-day average (data/breadth.py)
        "breadth": lambda n=50, market="idx": br.for_bars(df, int(n), str(market)),
        # per-stock context (IDX): foreign net buy over n sessions as a fraction of traded value, and the number of
        # those sessions with foreign net buying (data/foreign.py; exchange data from 2021-11-23)
        "foreign_net": lambda n=20: fo.for_bars(df, "share", int(n)),
        "foreign_buy_days": lambda n=20: fo.for_bars(df, "days", int(n)),
    }


def _local(index: pd.DatetimeIndex, tz: str) -> pd.DatetimeIndex:
    idx = index if index.tz is not None else index.tz_localize("UTC")
    return idx.tz_convert(tz)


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

"""Tests for the strategy DSL, detectors and native engine. Run: make test"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.backtest import engine, metrics
from edgewise.data.market import synthetic
from edgewise.strategies.expr import Evaluator, ExprError, build_functions
from edgewise.strategies.spec import StrategySpec, Side, build_signals, load_spec

ROOT = Path(__file__).resolve().parents[1]

CALLS = [
    "sma(close,20)", "ema(close,20)", "rsi(close,14)", "atr(14)", "highest(high,20)", "lowest(low,20)",
    "bb_upper(close)", "bb_lower(close)", "vwap(20)", "crosses_above(close, ema(close,20))",
    "crosses_below(close, ema(close,20))", "rising(close,3)", "falling(close)", "prev(close,2)",
    "swing_high(3)", "swing_low(3)", "bos_up(3)", "bos_down(3)", "sweep_low(3)", "sweep_high(3)",
    "fvg_bull(10)", "fvg_bear(10)", "in_fvg_bull(20)", "in_fvg_bear(20)", "discount(50)", "premium(50)",
    "wma(close,20)", "hma(close,20)", "dema(close,20)", "tema(close,20)", "macd(close)", "macd_hist(close)",
    "adx(14)", "plus_di()", "supertrend()", "supertrend_dir()", "tenkan()", "kijun()", "senkou_a()",
    "senkou_b()", "donchian_upper(20)", "linreg_slope(close,20)", "stoch_k()", "stoch_d()", "cci()",
    "williams_r()", "roc(close)", "keltner_upper()", "hist_vol(close)", "bb_width(close)", "squeeze()",
    "obv()", "mfi()", "cmf()", "avwap('D')", "rvol()", "bar_delta()", "cvd()", "poc(60,20)", "pdh()",
    "pdl()", "pwh()", "pivot('r1')", "fib(0.618, 100)", "fib_ext(1.618, 100)", "equal_highs()",
    "equal_lows()", "zscore(close,20)", "pct_rank(close,50)", "efficiency(close,10)", "ha_close()",
    "session('london')", "hour('Asia/Jakarta')",
]


@pytest.fixture(scope="module")
def df():
    return synthetic("tests", "1h", n=900)


@pytest.mark.parametrize("expr", CALLS)
def test_every_function_is_causal(df, expr):
    """Value at bar k must not change when future bars are added (no lookahead)."""
    full = Evaluator(df).eval(expr)
    for k in (400, 650, 899):
        part = Evaluator(df.iloc[: k + 1]).eval(expr)
        a, b = full.iloc[k], part.iloc[k]
        if isinstance(a, (bool, np.bool_)) or isinstance(b, (bool, np.bool_)):
            assert bool(a) == bool(b), f"{expr} leaks the future at bar {k}"
        else:
            assert (pd.isna(a) and pd.isna(b)) or np.isclose(a, b, rtol=1e-6, atol=1e-9), \
                f"{expr} leaks the future at bar {k}: {a} vs {b}"


def test_every_dsl_function_is_covered_by_causality_test(df):
    tested = {c.split("(")[0] for c in CALLS}
    assert set(build_functions(df)) - tested <= {"min", "max", "abs", "weekday", "pdc", "pwl", "range_pos",
                                                 "macd_signal", "minus_di", "donchian_lower",
                                                 "donchian_mid", "keltner_lower"}


@pytest.mark.parametrize("bad", ["__import__('os')", "close.__class__", "open('x')", "exec('1')",
                                 "[c for c in close]", "lambda: 1", "unknown_name > 1"])
def test_expressions_are_sandboxed(df, bad):
    with pytest.raises(ExprError):
        Evaluator(df).eval(bad)


def _toy(n=12):
    idx = pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC")
    base = np.full(n, 100.0)
    return pd.DataFrame({"open": base, "high": base + 1, "low": base - 1, "close": base, "volume": 1000.0},
                        index=idx)


def _spec(rule="close > 0 and prev(close,0) > 0", **exit_kw) -> StrategySpec:
    return StrategySpec(name="t", path=None, market="crypto", symbols=["SYNTH:t"], timeframe="1h",
                        start=None, end=None, indicators={}, long=Side(rules=[rule]), short=None,
                        exit={"stop": {"type": "percent", "value": 5}, "target": {"type": "rr", "value": 2},
                              **exit_kw},
                        risk={"initial_equity": 10_000, "risk_per_trade_pct": 1},
                        costs={"fee_pct": 0.0, "slippage_bps": 0.0})


def test_signal_fills_next_bar_open():
    df = _toy()
    df.loc[df.index[5], "close"] = 101  # rule true only on bar 5
    df.loc[df.index[6], "open"] = 102
    res = engine.run(_spec(rule="close > 100.5"), df, "SYNTH:t")
    t = res.trades.iloc[0]
    assert t["entry_time"] == df.index[6]
    assert t["entry"] == pytest.approx(102)


def test_stop_assumed_before_target_when_both_hit():
    df = _toy()
    df.loc[df.index[2], "close"] = 101
    df.loc[df.index[3], ["open", "high", "low"]] = [100, 120, 80]  # touches both
    res = engine.run(_spec(rule="close > 100.5"), df, "SYNTH:t")
    assert res.trades.iloc[0]["reason"] == "stop"
    assert res.trades.iloc[0]["r"] == pytest.approx(-1.0, abs=1e-6)


def test_idx_lot_rounding():
    df = _toy()
    df.loc[df.index[2], "close"] = 101
    spec = _spec(rule="close > 100.5")
    spec.costs = {"fee_pct": 0.0, "slippage_bps": 0.0, "lot_size": 100}
    spec.risk["initial_equity"] = 1_000_000
    res = engine.run(spec, df, "IDX:TEST")
    assert res.trades.iloc[0]["qty"] % 100 == 0 and res.trades.iloc[0]["qty"] > 0
    spec.risk["initial_equity"] = 10_000  # too small for one lot at this stop → no trade, not a fake fill
    assert engine.run(spec, df, "IDX:TEST").trades.empty


def test_examples_run_and_gate(tmp_path):
    for f in (ROOT / "strategies" / "examples").glob("*.yaml"):
        spec = load_spec(f)
        data = synthetic(f.stem, spec.timeframe, n=2500)
        sig = build_signals(spec, data)
        assert sig["long_entry"].sum() + sig["short_entry"].sum() > 0, f.name
        res = engine.run(spec, data, "SYNTH:x")
        s = metrics.stats(res.trades, res.equity, spec.timeframe, 10_000)
        g = metrics.gates(s, s, s)
        assert metrics.verdict(g) in {"reject", "iterate", "forward-test"}


def test_template_is_valid_yaml_and_loads(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text((ROOT / "strategies" / "_template.yaml").read_text().replace("__NAME__", "X"))
    spec = load_spec(p)
    assert spec.name == "X" and spec.long is not None

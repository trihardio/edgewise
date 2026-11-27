"""Tests for the strategy DSL, detectors and native engine. Run: make test"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.backtest import engine, metrics
from edgewise.data.market import synthetic
from edgewise.strategies.expr import Evaluator, ExprError, build_functions
from edgewise.strategies.spec import Side, StrategySpec, build_signals, load_spec

ROOT = Path(__file__).resolve().parents[1]

CALLS = [
    "sma(close,20)", "ema(close,20)", "rsi(close,14)", "atr(14)", "highest(high,20)", "lowest(low,20)",
    "bb_upper(close)", "bb_lower(close)", "vwap(20)", "crosses_above(close, ema(close,20))",
    "crosses_below(close, ema(close,20))", "rising(close,3)", "falling(close)", "prev(close,2)",
    "swing_high(3)", "swing_low(3)", "bos_up(3)", "bos_down(3)", "sweep_low(3)", "sweep_high(3)",
    "fvg_bull(10)", "fvg_bear(10)", "in_fvg_bull(20)", "in_fvg_bear(20)", "discount(50)", "premium(50)",
    "wma(close,20)", "hma(close,20)", "dema(close,20)", "tema(close,20)", "macd(close)", "macd_hist(close)",
    "adx(14)", "plus_di()", "supertrend()", "supertrend_dir()", "tenkan()", "kijun()", "senkou_a()",
    "senkou_b()", "donchian_upper(20)", "linreg_slope(close,20)", "stoch_k()", "stoch_d()", "stoch_rsi_k(close)", "stoch_rsi_d(close)", "cci()",
    "williams_r()", "roc(close)", "keltner_upper()", "hist_vol(close)", "bb_width(close)", "squeeze()",
    "obv()", "mfi()", "cmf()", "avwap('D')", "rvol()", "bar_delta()", "cvd()", "poc(60,20)", "pdh()",
    "pdl()", "pwh()", "pivot('r1')", "fib(0.618, 100)", "fib_ext(1.618, 100)", "equal_highs()",
    "equal_lows()", "zscore(close,20)", "pct_rank(close,50)", "efficiency(close,10)", "ha_close()",
    "session('london')", "hour('Asia/Jakarta')", "day_high()", "day_low('America/New_York')",
    # zones and levels (ta/zones.py)
    "in_ob_bull(3)", "in_ob_bear(3)", "in_demand(1.2)", "in_supply(1.2)", "support(5)", "resistance(5)",
    "near_support(5)", "near_resistance(5)", "sr_flip_bull(5)", "sr_flip_bear(5)", "breakout_retest_bull(3)",
    "breakout_retest_bear(3)", "cisd_bull()", "cisd_bear(2)", "fib_retrace(5)", "fib_retrace(5, 'down')",
    "in_fib_zone(0.5, 0.618, 5)", "golden_zone(5)", "fib75(5, 'down')", "poi_bull(3)", "poi_bear(3, 10)",
    "aoi_bull()", "aoi_bear()",
    # range-based volatility (ta/volatility.py)
    "parkinson_vol(20)", "gk_vol(20)", "rs_vol(20)", "gkyz_vol(20)", "yz_vol(20, 8760)",
    # candlesticks and trend lines (ta/candles.py, ta/lines.py)
    "candle('dark_cloud')", "candle('doji')", "candle('dragonfly_doji')", "candle('engulfing_bear')",
    "candle('engulfing_bull')", "candle('evening_star')", "candle('gravestone_doji')", "candle('hammer')",
    "candle('hanging_man')", "candle('inverted_hammer')", "candle('marubozu_bear')", "candle('marubozu_bull')",
    "candle('morning_star')", "candle('piercing')", "candle('shooting_star')", "candle('spinning_top')",
    "candle('three_black_crows')", "candle('three_white_soldiers')", "candle('tweezer_bottom')",
    "candle('tweezer_top')", "candle('hammer', 0)", "body_pct()", "shadow_ratio()", "range_norm(14)",
    "trendline('up', 5)", "trendline('down', 3)",
    # harmonic and AB=CD zones (ta/harmonic.py)
    "harmonic_zone('bull', 3)", "harmonic_zone('bear', 3)", "abcd('bull', 3)", "abcd('bear', 3)",
    # market context (data/breadth.py; its timing has its own tests in test_breadth.py)
    "breadth(50)", "vratio(close, 5, 120)", "autocorr(close, 60, 1)",
    # per-stock context (data/foreign.py; its timing has its own tests in test_foreign.py)
    "foreign_net(20)", "foreign_buy_days(20)",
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


# ── zones: behaviour on hand-built bars ──────────────────────────────────────────────────────────────────────────
def _bars(rows):
    """rows of (open, high, low, close); 1h bars from 2024-01-01."""
    idx = pd.date_range("2024-01-01", periods=len(rows), freq="1h", tz="UTC")
    o, h, l, c = zip(*rows)
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": 1.0}, index=idx)


def test_cisd_bull_fires_on_close_above_first_open_of_down_run():
    from edgewise.ta.zones import cisd_bull
    rows = [(10, 10.5, 9.5, 10)] * 3 + [(10, 10.1, 9.4, 9.5), (9.5, 9.6, 9.0, 9.1), (9.1, 9.2, 8.8, 8.9),  # down run
            (8.9, 9.6, 8.9, 9.5),   # up candle, close 9.5 < run's first open 10 → no CISD yet
            (9.5, 10.4, 9.4, 10.3)]  # closes above 10 → CISD
    out = cisd_bull(_bars(rows)).tolist()
    assert out[-1] is True and not any(out[:-1])


def test_order_block_is_last_down_candle_before_break_and_needs_a_retest():
    from edgewise.ta.zones import in_ob_bull
    flat = [(10, 10.2, 9.8, 10)] * 3
    swing = [(10, 11, 10, 10.8), (10.8, 10.9, 10.3, 10.4), (10.4, 10.5, 10.0, 10.1), (10.1, 10.2, 9.9, 10.0)]
    down = [(10.0, 10.1, 9.6, 9.7)]                      # the order block candle (last down-close before the break)
    brk = [(9.7, 11.6, 9.7, 11.5)]                        # closes above the swing high 11 → bos_up
    away = [(11.5, 12, 11.4, 11.9)] * 2
    back = [(11.9, 11.9, 9.9, 10.2)]                      # trades into 9.6–10.1 and closes inside
    df = _bars(flat + swing + flat + down + brk + away + back)
    out = in_ob_bull(df, n=3).tolist()
    assert out[-1] is True and not any(out[:-1])


def test_fib_retrace_up_leg_measures_from_the_swing_high():
    from edgewise.ta.zones import fib_retrace
    up = [(10 + i, 10.5 + i, 9.5 + i, 10 + i) for i in range(8)]          # rally to a high near 17.5
    down = [(17 - i, 17.2 - i, 16.5 - i, 16.8 - i) for i in range(6)]     # pullback confirms the swing high
    df = _bars([(10, 10.2, 9.0, 9.5)] * 6 + up + down)
    r = fib_retrace(df, n=3).dropna()
    assert not r.empty and (r >= 0).all()



def test_oos_equity_leaves_out_a_trade_entered_in_sample():
    """A trade entered before the cut counts in-sample, so its gain after the cut must not move OOS return/drawdown."""
    idx = pd.date_range("2024-01-01", periods=10, freq="D", tz="UTC")
    equity = pd.Series([100, 100, 100, 100, 100, 100, 105, 110, 110, 112.0], index=idx)  # cut at bar 7 (30% OOS)
    trades = pd.DataFrame({"entry_time": [idx[5], idx[8]], "exit_time": [idx[7], idx[9]], "pnl": [10.0, 2.0], "r": [1.0, 0.2]})
    (t_is, _), (t_oos, e_oos), cut = metrics.split_is_oos(trades, equity, 0.3)
    assert cut == idx[7] and len(t_is) == 1 and len(t_oos) == 1
    assert e_oos.index[0] == idx[7]  # the in-sample trade exits on the cut bar: nothing to skip
    longer = trades.assign(exit_time=[idx[8], idx[9]])  # in-sample trade still open past the cut: OOS waits for its exit
    (_, e_is2), (_, e_oos2), _ = metrics.split_is_oos(longer, equity, 0.3)
    assert e_oos2.index[0] == idx[8] and e_is2.index[-1] == idx[7]


def test_abcd_zone_fires_where_cd_equals_ab():
    """A 110 high, B 100 low, C 106 high (0.6 of AB), then a fall: the bullish D zone is 106 - 10 x (1.0..1.272) =
    93.28..96. It must fire only once price trades into that band, and only after C is a confirmed swing."""
    path = [104, 107, 110, 107, 104, 100, 103, 106, 104, 102, 100, 98, 96.5, 95.5, 94, 97]
    idx = pd.date_range("2024-01-01", periods=len(path), freq="h", tz="UTC")
    c = pd.Series(path, index=idx, dtype=float)
    df = pd.DataFrame({"open": c, "high": c + 0.1, "low": c - 0.1, "close": c, "volume": 1.0})
    hit = Evaluator(df).eval("abcd('bull', 1)")
    assert list(np.flatnonzero(hit)) == [13, 14]          # 95.5 and 94 are in the zone; 96.5 is just above it
    assert not Evaluator(df).eval("abcd('bear', 1)").any()


def test_trades_carry_mfe_and_mae_in_r():
    """MFE/MAE come from the bars while open; an intrabar stop caps MAE at -1R (the rest of the bar came after)."""
    spec = load_spec("strategies/examples/ema-pullback.yaml")
    res = engine.run(spec, synthetic("mfe", "4h", n=1500), "SYNTH:mfe", costs=engine.Costs(0, 0, 0, 0))
    t = res.trades
    assert {"mfe_r", "mae_r"} <= set(t.columns) and len(t) > 5
    assert (t["mfe_r"] >= t["r"] - 1e-9).all() and (t["mae_r"] <= t["r"] + 1e-9).all()   # the exit lies between them
    assert (t["mfe_r"] >= -1e-9).all() and (t["mae_r"] <= 1e-9).all()
    stops = t[t["reason"] == "stop"]
    assert len(stops) == 0 or (stops["mae_r"] >= -1 - 1e-9).all()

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
    "obv()", "mfi()", "cmf()", "avwap('D')", "rvol()", "bar_delta()", "cvd()", "poc(60,20)", "vah(60,20)", "val(60,20,80)", "pdh()",
    "pdl()", "pwh()", "pivot('r1')", "fib(0.618, 100)", "fib_ext(1.618, 100)", "equal_highs()",
    "equal_lows()", "zscore(close,20)", "pct_rank(close,50)", "efficiency(close,10)", "ha_close()",
    "session('london')", "hour('Asia/Jakarta')", "day_high()", "day_low('America/New_York')",
    # zones and levels (ta/zones.py)
    "in_ob_bull(3)", "in_ob_bear(3)", "breaker_bull(3)", "breaker_bear(3)", "in_demand(1.2)", "in_supply(1.2)", "support(5)", "resistance(5)",
    "near_support(5)", "near_resistance(5)", "sr_flip_bull(5)", "sr_flip_bear(5)", "breakout_retest_bull(3)",
    "breakout_retest_bear(3)", "cisd_bull()", "cisd_bear(2)", "fib_retrace(5)", "fib_retrace(5, 'down')",
    "in_fib_zone(0.5, 0.618, 5)", "golden_zone(5)", "fib75(5, 'down')", "poi_bull(3)", "poi_bear(3, 10)",
    "aoi_bull()", "aoi_bear()",
    # range-based volatility (ta/volatility.py)
    "taker(4)", "zscore(taker(4), 50)",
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
    "breadth(50)", "regime('idx')", "regime('crypto')", "vratio(close, 5, 120)", "autocorr(close, 60, 1)", "hurst(close, 120)",
    "half_life(close - sma(close, 50), 100)",
    # per-stock context (data/foreign.py; its timing has its own tests in test_foreign.py)
    "foreign_net(20)", "foreign_buy_days(20)",
    # crypto market factor (strategies/expr.py _btc; its BTC-side timing has its own tests in test_btc_context.py)
    "btc('close > sma(close, 50)')", "btc('rsi(close, 14)')",
    # cross-sectional rank and perp funding (crypto round 2; real-source timing in test_xrank_funding.py)
    "xrank('roc(close, 14)')", "funding(7)",
    # perp premium and listing age (crypto round 7; real-source timing in test_basis_listing_age.py)
    "basis(1)", "basis(1 / 24)", "listing_age()",
    # Binance delisting notices (crypto round 10; real-source timing in test_delisting_notice.py)
    "delisting_notice()", "notice_atr(24)",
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


def test_a_date_puts_every_trade_entered_from_it_out_of_sample():
    """--oos-from: the cut is the date, not a share of the bars, so a coin whose trades sit early in its history still
    gets out-of-sample trades; a date before the first bar leaves nothing in-sample."""
    idx = pd.date_range("2024-01-01", periods=10, freq="D", tz="UTC")
    equity = pd.Series([100.0] * 10, index=idx)
    trades = pd.DataFrame({"entry_time": [idx[1], idx[3]], "exit_time": [idx[2], idx[4]], "pnl": [1.0, 1.0], "r": [1.0, 1.0]})
    (t_is, _), (t_oos, _), cut = metrics.split_is_oos(trades, equity, "2024-01-03")
    assert cut == idx[2] and list(t_is["entry_time"]) == [idx[1]] and list(t_oos["entry_time"]) == [idx[3]]
    (t_is, _), (t_oos, e_oos), _ = metrics.split_is_oos(trades, equity, "2023-06-01")
    assert t_is.empty and len(t_oos) == 2 and e_oos.index[0] == idx[0]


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


def test_crypto_trades_pay_funding_for_the_hours_they_are_held():
    """Perpetuals pay funding every 8 hours. The engine charges `funding_pct_8h` of the position's notional per 8 hours
    held, to longs and shorts alike (conservative: real funding often pays shorts), so a crypto result cannot leave
    the cost out. Without the charge the same trades are unchanged."""
    spec = load_spec("strategies/examples/ema-pullback.yaml")
    df = synthetic("fund", "4h", n=1500)
    free = engine.run(spec, df, "SYNTH:fund", costs=engine.Costs(0, 0, 0, 0)).trades
    paid = engine.run(spec, df, "SYNTH:fund", costs=engine.Costs(0, 0, 0, 0, funding_pct_8h=0.01)).trades
    assert len(free) == len(paid) > 5 and (free["funding"] == 0).all()
    hours = (paid["exit_time"] - paid["entry_time"]).dt.total_seconds() / 3600
    want = paid["entry"] * paid["qty"] * 0.0001 * hours / 8
    d = np.where(paid["side"] == "long", 1, -1)
    gross = d * (paid["exit"] - paid["entry"]) * paid["qty"]  # no fees or slippage here: only funding separates them
    assert np.allclose(paid["funding"], want, rtol=1e-9) and np.allclose(paid["pnl"], gross - want, rtol=1e-9, atol=1e-9)
    assert engine.Costs(0.1, 0.1, 2, 0, funding_pct_8h=0.01).scaled(2).funding_pct_8h == 0.02


# ── exit.manage: partial take-profits, break-even, ATR trail (2026-11-28) ─────────────────────────────────────────
def _run_up_then_back(**manage):
    df = _toy(12)
    df.loc[df.index[5], "close"] = 101                                     # signal on bar 5 → entry at bar 6 open
    df.loc[df.index[6], ["open", "high", "low", "close"]] = [102, 103, 101, 102]
    df.loc[df.index[7], ["open", "high", "low", "close"]] = [102, 109, 101.5, 108]   # reaches +1R (stop 5% away)
    df.loc[df.index[8], ["open", "high", "low", "close"]] = [108, 108, 100, 100]     # falls back through entry
    spec = _spec(rule="close > 100.5", manage=manage)
    spec.exit["target"] = {"type": "none"}
    return engine.run(spec, df, "SYNTH:t").trades.iloc[0]


def test_partial_then_breakeven_keeps_half_a_r():
    t = _run_up_then_back(partials=[{"at_r": 1, "pct": 50}], breakeven_at_r=1)
    assert t["partials"] == 1
    assert t["reason"] == "stop" and t["exit"] == pytest.approx(t["entry"])        # the rest left at break-even
    assert t["r"] == pytest.approx(0.5, abs=1e-6)                                  # half the size took +1R


def test_without_management_the_same_trade_loses():
    t = _run_up_then_back()
    assert t["partials"] == 0 and t["r"] < 0


def test_breakeven_moves_only_from_the_next_bar():
    # bar 7 reaches +1R and its low stays above the first stop: the stop is still the first one on bar 7
    t = _run_up_then_back(breakeven_at_r=1)
    assert t["exit_time"] == _toy(12).index[8]


def test_lock_moves_the_stop_into_profit_from_the_next_bar():
    t = _run_up_then_back(lock=[{"at_r": 1, "to_r": 0.5}])                         # SL+: +1R reached, +0.5R kept
    assert t["reason"] == "stop" and t["r"] == pytest.approx(0.5, abs=1e-6)
    assert t["exit_time"] == _toy(12).index[8]                                     # never on the bar that reached +1R
    steps = _run_up_then_back(lock=[{"at_r": 1, "to_r": 0.5}, {"at_r": 3, "to_r": 2}])
    assert steps["r"] == pytest.approx(0.5, abs=1e-6)                              # +3R never came: the first step holds
    both = _run_up_then_back(partials=[{"at_r": 1, "pct": 50}], lock=[{"at_r": 1, "to_r": 0.5}])
    assert both["partials"] == 1 and both["r"] == pytest.approx(0.75, abs=1e-6)    # half at +1R, half at +0.5R


def test_take_early_closes_a_winner_at_the_next_open_only():
    t = _run_up_then_back(take_early={"long": "close > 107", "min_r": 0.5})        # true on bar 7's close (+1.19R)
    assert t["reason"] == "early_profit" and t["exit_time"] == _toy(12).index[8] and t["exit"] == pytest.approx(108)
    assert _run_up_then_back(take_early={"long": "close > 107", "min_r": 2})["reason"] != "early_profit"
    loser = _run_up_then_back(take_early={"long": "close < 1000", "min_r": 0.5})   # always true: waits for +0.5R
    assert loser["exit_time"] == _toy(12).index[8]


def test_managed_shorts_lock_and_take_early_mirror_longs():
    df = _toy(12)
    df.loc[df.index[5], "close"] = 99
    df.loc[df.index[6], ["open", "high", "low", "close"]] = [98, 99, 97, 98]
    df.loc[df.index[7], ["open", "high", "low", "close"]] = [98, 98.5, 91, 92]     # past +1R (stop 5% away)
    df.loc[df.index[8], ["open", "high", "low", "close"]] = [92, 100, 92, 100]

    def run(**manage):
        spec = _spec(rule="close > 100.5", manage=manage)
        spec.long, spec.short = None, Side(rules=["close < 99.5"], confluences=[], min_score=0.0)
        spec.exit["target"] = {"type": "none"}
        return engine.run(spec, df, "SYNTH:t").trades.iloc[0]
    assert run(lock=[{"at_r": 1, "to_r": 0.5}])["r"] == pytest.approx(0.5, abs=1e-6)
    early = run(take_early={"short": "close < 93", "min_r": 0.5})
    assert early["side"] == "short" and early["reason"] == "early_profit" and early["exit"] == pytest.approx(92)


@pytest.mark.parametrize("bad", [{"break_even": 1}, {"partials": [{"at_r": 1, "pct": 60}, {"at_r": 2, "pct": 60}]},
                                 {"lock": [{"at_r": 1, "to_r": 1}]}, {"lock": [{"at_r": 1}]}, {"take_early": {"min_r": 1}}])
def test_a_wrong_manage_block_is_refused(bad, tmp_path):
    import yaml
    d = yaml.safe_load(Path("strategies/examples/ema-pullback.yaml").read_text())
    d["exit"]["manage"] = bad
    f = tmp_path / "x.yaml"
    f.write_text(yaml.safe_dump(d))
    with pytest.raises(ValueError, match="exit.manage"):
        load_spec(f)


def test_taker_is_a_volume_weighted_share_and_nan_without_order_flow(df):
    d = df[["open", "high", "low", "close", "volume"]].copy()
    d.attrs["symbol"] = "BYBIT:SOLUSDT.P"
    assert Evaluator(d).eval("taker(2)").isna().all()                      # no data: never a made-up value
    assert not Evaluator(d).eval_bool("zscore(taker(4), 50) > 0.5").any()  # and a rule that needs it never fires
    d["taker"], d["volume"] = 0.25, 1.0
    d.iloc[10, d.columns.get_loc("taker")], d.iloc[10, d.columns.get_loc("volume")] = 1.0, 3.0
    t = Evaluator(d).eval("taker(2)")
    assert t.iloc[9] == pytest.approx(0.25) and t.iloc[10] == pytest.approx((0.25 + 3) / 4) and t.iloc[12] == pytest.approx(0.25)


def test_perpetuals_pay_the_perp_fee_and_spot_keeps_the_spot_fee():
    spec = load_spec("strategies/examples/ema-pullback.yaml")
    fee = {}
    for sym in ("BINANCE:SOLUSDT", "BINANCE:SOLUSDT.P", "BYBIT:SOLUSDT.P"):
        spec.market, spec.symbols, spec.costs = "crypto", [sym], "market"
        c = engine.Costs.from_spec(spec)
        fee[sym] = (c.buy_fee_pct, c.sell_fee_pct, c.funding_pct_8h)
    assert fee == {"BINANCE:SOLUSDT": (0.1, 0.1, 0.01), "BINANCE:SOLUSDT.P": (0.05, 0.05, 0.01),
                   "BYBIT:SOLUSDT.P": (0.055, 0.055, 0.01)}


def test_atr_trail_lifts_the_stop():
    t = _run_up_then_back(trail={"length": 3, "mult": 1, "after_r": 0})
    assert t["exit_stop"] > t["stop"]


def test_exit_when_on_a_short_only_strategy_is_reported(tmp_path):
    """The engine reads `exit_when` for longs only: crypto round 4's first two short tests ran without their exit rule."""
    import yaml

    from edgewise.strategies.spec import validate
    d = {"name": "Short", "market": "crypto", "symbols": ["SYNTH:demo"], "timeframe": "1h", "long": None,
         "short": {"rules": ["close < open"]}, "exit": {"stop": {"type": "percent", "value": 2}, "exit_when": "close > open"}}
    path, df = tmp_path / "s.yaml", synthetic("demo", "1h")
    path.write_text(yaml.safe_dump(d))
    assert any("exit_short_when" in x for x in validate(load_spec(path), df))
    d["exit"]["exit_short_when"] = d["exit"].pop("exit_when")
    path.write_text(yaml.safe_dump(d))
    assert validate(load_spec(path), df) == []


# ── entry.limit: a sniper limit between the signal close and its stop (D-136) ─────────────────────────────────────
def _limit_run(bars: dict[int, list[float]], at=0.5, within=3):
    df = _toy(12)
    df.loc[df.index[5], "close"] = 101                     # signal: stop 5.05 below at 95.95, target 2R = 111.1
    for i, ohlc in bars.items():
        df.loc[df.index[i], ["open", "high", "low", "close"]] = ohlc
    spec = _spec(rule="close > 100.5")
    spec.raw["entry"] = {"limit": {"at": at, "within_bars": within}}
    return engine.run(spec, df, "SYNTH:t")


def test_a_limit_fills_at_its_price_and_keeps_the_signals_stop_and_target():
    res = _limit_run({6: [100, 101, 98, 99], 7: [99, 112, 99, 111]})
    t = res.trades.iloc[0]
    assert t["entry"] == pytest.approx(98.475) and t["stop"] == pytest.approx(95.95)
    assert t["reason"] == "target" and t["r"] == pytest.approx(5.0)    # 12.625 won over 2.525 risked
    assert res.meta["limit"]["filled"] == 1


def test_the_limit_is_never_filled_by_the_signal_bar_itself():
    res = _limit_run({5: [100, 101, 90, 101]})
    assert res.trades.empty and res.meta["limit"]["expired"] == 1


def test_no_target_on_the_fill_bar_its_high_may_have_come_first():
    res = _limit_run({6: [100, 112, 98, 99]})
    t = res.trades.iloc[0]
    assert t["entry_time"] == _toy(12).index[6] and t["reason"] == "end_of_data"   # held, not sold at 112 on bar 6


def test_the_stop_still_counts_on_the_fill_bar():
    res = _limit_run({6: [100, 101, 95, 96]})
    t = res.trades.iloc[0]
    assert t["reason"] == "stop" and t["r"] == pytest.approx(-1.0)


def test_an_unfilled_limit_expires_or_is_dropped_when_the_price_runs_to_the_target():
    assert _limit_run({8: [100, 101, 98, 99]}, within=2).meta["limit"]["expired"] == 1
    res = _limit_run({6: [100, 112, 99.5, 111]})
    assert res.trades.empty and res.meta["limit"]["ran_to_target"] == 1


# ── entry.stop: a buy stop above the signal bar's high (D-164) ─────────────────────────────────────────────────────
def _stop_run(bars: dict[int, list[float]], within=2, symbol="SYNTH:t"):
    df = _toy(12)
    bars = {5: [100, 103, 99, 101], **bars}                # signal: high 103 = the order, stop distance 5.05, target 2R
    for i, ohlc in bars.items():
        df.loc[df.index[i], ["open", "high", "low", "close"]] = ohlc
    spec = _spec(rule="close > 100.5")
    spec.raw["entry"] = {"stop": {"within_bars": within}}
    return engine.run(spec, df, symbol)


def test_a_buy_stop_fills_at_the_signal_high_and_measures_stop_and_target_from_the_fill():
    res = _stop_run({6: [100, 104, 99.5, 100], 7: [100, 114, 100, 100]})
    t = res.trades.iloc[0]
    assert t["entry"] == pytest.approx(103) and t["stop"] == pytest.approx(97.95)
    assert t["reason"] == "target" and t["r"] == pytest.approx(2.0)
    assert res.meta["stop"] == {"placed": 1, "filled": 1, "expired": 0, "gap_fills": 0}


def test_a_buy_stop_fills_at_the_open_when_the_bar_gaps_above_it():
    res = _stop_run({6: [105, 106, 104, 100]})
    assert res.trades.iloc[0]["entry"] == pytest.approx(105) and res.meta["stop"]["gap_fills"] == 1


def test_a_buy_stop_no_price_reaches_expires_and_makes_no_trade():
    res = _stop_run({8: [100, 110, 99, 100]})              # bar 8 is after its 2 live bars (6 and 7)
    assert res.trades.empty and res.meta["stop"]["expired"] == 1


def test_the_stop_loss_counts_on_a_buy_stops_fill_bar_but_its_open_does_not():
    t = _stop_run({6: [97, 104, 96.5, 100]}).trades.iloc[0]   # opened below the stop loss, before the fill
    assert t["reason"] == "stop" and t["r"] == pytest.approx(-1.0)


def test_an_idx_buy_stop_sits_one_tick_above_the_high():
    bars = {6: [100, 103.5, 99.5, 100]}                    # reaches 103, not 103 + the 1-rupiah tick
    assert not _stop_run(bars).trades.empty and _stop_run(bars, symbol="IDX:T").trades.empty


def test_entry_stop_is_checked():
    from edgewise.strategies.spec import check_entry

    assert check_entry({"stop": {"within_bars": 2}}) == []
    assert check_entry({"stop": {"within_bars": 0}}) != [] and check_entry({"stop": {"within_bars": 2, "at": 1}}) != []
    assert check_entry({"stop": {"within_bars": 2}, "limit": {"at": 0.5, "within_bars": 3}}) != []


# ── entry.confirm: a lower-timeframe confirmation after the signal closes ─────────────────────────────────────────
def _confirm_run(ltf_bars: dict[int, list[float]], trig=99, within=8, rule_short=False):
    """1h signal on bar 5 (close 101: signal stop 95.95, target 2R = 111.1); 15m bars, 4 per hour, flat at 100.
    The trigger is true on the 15m bar(s) whose close equals `trig`."""
    df = _toy(12)
    df.loc[df.index[5], "close"] = 101
    idx = pd.date_range(df.index[0], periods=48, freq="15min", tz="UTC")
    ltf = pd.DataFrame({"open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0, "volume": 1.0}, index=idx)
    for k, ohlc in ltf_bars.items():
        ltf.loc[ltf.index[k], ["open", "high", "low", "close"]] = ohlc
    spec = _spec(rule="close > 100.5")
    spec.raw["entry"] = {"confirm": {"tf": "15m", "within_bars": within, "trigger": f"close == {trig}",
                                     "stop": "close - lowest(low, 2)"}}
    return engine.run(spec, df, "SYNTH:t", ltf=ltf)


def test_confirm_enters_at_the_next_lower_open_with_its_smaller_stop_and_the_signals_target():
    # 15m bar 25 (06:15) closes at 99 = trigger; bar 26 opens at 99.2 -> entry; stop 99.2 - (99 - 98.5) = 98.7
    res = _confirm_run({25: [100, 100.2, 98.5, 99], 26: [99.2, 100, 99, 99.5]})
    t = res.trades.iloc[0]
    assert t["entry"] == pytest.approx(99.2) and t["stop"] == pytest.approx(98.7)
    assert t["target"] == pytest.approx(111.1) and t["entry_time"] == _toy(12).index[6]
    assert res.meta["confirm"]["filled"] == 1


def test_confirm_never_fills_on_a_trigger_before_the_signal_close():
    """Causality: the trigger fires only on 15m bars inside the signal bar (05:00-05:45), never after its close."""
    res = _confirm_run({21: [100, 100.2, 98.5, 99], 23: [100, 100.2, 98.5, 99]})
    assert res.trades.empty and res.meta["confirm"]["expired"] == 1


def test_confirm_fill_bar_counts_only_the_lower_bars_after_the_fill():
    # a low of 97 at 06:00 (before the trigger) must not stop the trade whose stop is 98.7, set at 06:30
    res = _confirm_run({24: [100, 100.2, 97, 100], 25: [100, 100.2, 98.5, 99], 26: [99.2, 100, 99, 99.5]})
    assert res.trades.iloc[0]["reason"] == "end_of_data"


def test_confirm_is_dropped_when_the_signals_stop_trades_first_or_it_expires():
    res = _confirm_run({24: [100, 100.2, 95, 99]})               # under 95.95 before any trigger
    assert res.trades.empty and res.meta["confirm"]["stopped_out"] == 1
    res = _confirm_run({25: [100, 100.2, 98.5, 99]}, within=1)  # trigger on the 2nd bar, only 1 allowed
    assert res.trades.empty and res.meta["confirm"]["expired"] == 1


def test_confirm_spec_is_checked():
    from edgewise.strategies.spec import check_entry
    ok = {"confirm": {"tf": "1h", "within_bars": 24, "trigger": "bos_up(3)", "stop": "close - lowest(low, 12)"}}
    assert check_entry(ok) == []
    assert any("trigger_short" in x for x in check_entry(ok, short=True))
    assert check_entry({"confirm": {"tf": "1h", "within_bars": 0, "trigger": "x", "stop": "y"}}) != []
    assert check_entry({"confirm": ok["confirm"], "limit": {"at": 0.5, "within_bars": 3}}) != []


def _stock_hours(days: list[str], first_volume: float = 1000.0) -> pd.DataFrame:
    """Three hourly bars a session (02:00-04:00 UTC = 09:00-11:00 Jakarta) on the given dates, rising by 1 a bar."""
    idx = pd.DatetimeIndex([pd.Timestamp(f"{d} {h:02d}:00", tz="UTC") for d in days for h in (2, 3, 4)])
    close = 100.0 + np.arange(len(idx))
    vol = np.where(idx.hour == 2, first_volume, 1000.0)
    return pd.DataFrame({"open": close - 0.5, "high": close + 1, "low": close - 1, "close": close, "volume": vol}, index=idx)


def test_prior_day_levels_skip_days_with_no_bars():
    """Round 13, W1: the prior day's high, low and close were empty on every Monday and after a holiday, because the
    shift counted calendar days. Friday 2026-12-04, then Monday 12-07, then Wednesday 12-09 (Tuesday shut)."""
    from edgewise.ta import library as lib
    df = _stock_hours(["2026-12-04", "2026-12-07", "2026-12-09"])
    p = lib.prior_period(df, "D")
    fri, mon = df.loc["2026-12-04"], df.loc["2026-12-07"]
    assert p.loc["2026-12-04"].isna().all().all()                       # no day before the first one
    assert (p.loc["2026-12-07", "high"] == fri["high"].max()).all()     # Monday reads Friday
    assert (p.loc["2026-12-07", "close"] == fri["close"].iloc[-1]).all()
    assert (p.loc["2026-12-09", "low"] == mon["low"].min()).all()       # the day after a holiday reads the last session
    wk = _stock_hours(["2026-11-25", "2026-12-02", "2026-12-03", "2026-12-16"])   # three weeks, then one with no bars
    week = lib.prior_period(wk, "W")
    assert (week.loc["2026-12-03", "high"] == wk.loc["2026-11-25", "high"].max()).all()   # mid-week reads LAST week,
    assert (week.loc["2026-12-16", "high"] == wk.loc["2026-12-02":"2026-12-03", "high"].max()).all()  # not the one before
    month = lib.prior_period(_stock_hours(["2026-10-30", "2026-11-02", "2026-12-01"]), "M")
    assert (month.loc["2026-12-01", "close"] == 105.0).all() and (month.loc["2026-11-02", "close"] == 102.0).all()


def test_day_vwap_has_a_value_when_the_first_bar_has_no_volume():
    """Round 13, W1: Yahoo gives the first hourly bar of an IDX session volume 0 on most days, which left the day's
    VWAP empty on that bar. With nothing traded yet the VWAP is the bar's own typical price."""
    from edgewise.ta import library as lib
    df = _stock_hours(["2026-12-07", "2026-12-08"], first_volume=0.0)
    vw = lib.anchored_vwap(df, "D")
    tp = (df["high"] + df["low"] + df["close"]) / 3
    assert vw.notna().all()
    first = df.index.hour == 2
    assert (vw[first] == tp[first]).all()
    day = df.loc["2026-12-07"]                                          # later bars: only bars that carry volume count
    want = (tp[day.index[1:]] * 1000.0).cumsum() / np.array([1000.0, 2000.0])
    assert np.allclose(vw[day.index[1:]], want)
    full = _stock_hours(["2026-12-07"])                                 # a normal day is unchanged
    assert np.allclose(lib.anchored_vwap(full, "D"), (((full["high"] + full["low"] + full["close"]) / 3) * 1000).cumsum() / (1000 * np.arange(1, 4)))

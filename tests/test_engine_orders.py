"""Pending stop-order mode (backtest/orders.py): every outcome below is computed by hand. Run: make test

Setup used by most tests: hourly UTC bars, orders placed 00:00 UTC, flat 16:58 New York (21:58 UTC in winter, so the
bar stamped 21:00 is the last active bar). Constant levels keep the arithmetic visible: buy stop 110 / stop 90,
sell stop 90 / stop 110, target 2R from the fill. Costs are zero, risk 1% of 10,000 = 100 per leg.
"""

import numpy as np
import pandas as pd
import pytest

from edgewise.backtest import engine
from edgewise.backtest.orders import parse
from edgewise.data.market import synthetic
from edgewise.strategies.spec import Side, StrategySpec, load_spec

BOTH = {"place_at": "00:00", "flat_at": "16:58", "flat_tz": "America/New_York",
        "long": {"entry": "110", "stop": "90"}, "short": {"entry": "90", "stop": "110"}}
LONG = {**BOTH} | {"short": None}


def mk(orders: dict) -> StrategySpec:
    return StrategySpec(name="orders-test", path=None, market="commodity", symbols=["COMEX:GC1!"], timeframe="1h",
                        start=None, end=None, indicators={}, long=None, short=None,
                        exit={"target": {"type": "rr", "value": 2}},
                        risk={"initial_equity": 10_000, "risk_per_trade_pct": 1.0, "max_position_pct": 10_000},
                        costs={"fee_pct": 0.0, "slippage_bps": 0.0}, raw={"orders": orders})


def day(date: str, over: dict[int, tuple] | None = None, base: float = 100.0) -> pd.DataFrame:
    """24 hourly bars of `date` (flat at `base`), `over` = {hour: (open, high, low, close)}, plus the previous 23:00 bar."""
    idx = pd.date_range(f"{date} 00:00", periods=24, freq="1h", tz="UTC")
    idx = idx.insert(0, idx[0] - pd.Timedelta(hours=1))
    rows = {t: (base, base, base, base) for t in idx}
    for h, ohlc in (over or {}).items():
        rows[idx[1 + h]] = ohlc
    df = pd.DataFrame.from_dict(rows, orient="index", columns=["open", "high", "low", "close"])
    df["volume"] = 1000.0
    return df


def run(orders: dict, df: pd.DataFrame):
    return engine.run(mk(orders), df, "COMEX:GC1!")


def test_buy_stop_fills_at_level_and_hits_2r_target():
    r = run(BOTH, day("2025-01-14", {3: (100, 111, 99, 108), 5: (108, 151, 108, 150)}))
    t = r.trades
    assert len(t) == 1
    row = t.iloc[0]
    assert (row["side"], row["entry"], row["exit"], row["reason"]) == ("long", 110.0, 150.0, "target")
    assert row["stop"] == 90.0 and row["target"] == 150.0  # 2R from the fill: 110 + 2 * (110 - 90)
    assert row["r"] == pytest.approx(2.0)
    assert row["pnl"] == pytest.approx(200.0)  # qty 100 / 20 = 5 units * 40
    assert row["entry_time"] == pd.Timestamp("2025-01-14 03:00", tz="UTC")
    assert row["exit_time"] == pd.Timestamp("2025-01-14 05:00", tz="UTC")


def test_gap_open_beyond_the_level_fills_at_the_open_and_target_is_2r_from_that_fill():
    r = run(BOTH, day("2025-01-14", {3: (112, 113, 111, 112), 4: (112, 157, 112, 156)}))
    row = r.trades.iloc[0]
    assert row["entry"] == 112.0 and row["target"] == 156.0  # dist 112 - 90 = 22, target 112 + 44
    assert row["reason"] == "target" and row["r"] == pytest.approx(2.0)
    assert r.meta["orders"]["gap_fills"] == 1


def test_short_side_mirrors_the_long_side():
    r = run(BOTH, day("2025-01-14", {2: (100, 101, 89, 95), 4: (95, 95, 49, 50)}))
    row = r.trades.iloc[0]
    assert (row["side"], row["entry"], row["exit"], row["reason"]) == ("short", 90.0, 50.0, "target")
    assert row["r"] == pytest.approx(2.0)  # stop 110, dist 20, target 90 - 40


def test_gap_through_the_stop_fills_at_the_open():
    r = run(LONG, day("2025-01-14", {2: (100, 111, 99, 108), 3: (80, 85, 79, 82)}))
    row = r.trades.iloc[0]
    assert row["reason"] == "stop_gap" and row["exit"] == 80.0
    assert row["r"] == pytest.approx(-1.5)  # (80 - 110) / 20


def test_no_oco_the_other_order_stays_live_and_both_legs_are_open_together():
    orders = {**BOTH, "long": {"entry": "110", "stop": "85"}, "short": {"entry": "90", "stop": "115"}}
    r = run(orders, day("2025-01-14", {2: (100, 111, 99, 105), 4: (105, 106, 89, 91)}))
    t = r.trades.set_index("side")
    assert set(t.index) == {"long", "short"}
    assert t.loc["long", "entry_time"] == pd.Timestamp("2025-01-14 02:00", tz="UTC")
    assert t.loc["short", "entry_time"] == pd.Timestamp("2025-01-14 04:00", tz="UTC")  # filled while the long was open
    assert (t["reason"] == "flat_time").all()
    assert t.loc["long", "exit_time"] == t.loc["short", "exit_time"] == pd.Timestamp("2025-01-14 21:00", tz="UTC")
    assert t.loc["long", "r"] == pytest.approx(-0.4) and t.loc["short", "r"] == pytest.approx(-0.4)  # 100 vs 110 / 90, risk 25
    assert r.meta["orders"]["days_both_legs"] == 1


def test_both_orders_trigger_in_one_bar_both_legs_open_and_stop_first_rule_applies():
    r = run(BOTH, day("2025-01-14", {2: (100, 111, 89, 100)}))
    t = r.trades.set_index("side")
    assert len(t) == 2
    assert t.loc["long", "exit"] == 90.0 and t.loc["short", "exit"] == 110.0
    assert t["reason"].tolist() == ["stop", "stop"] and t["r"].tolist() == pytest.approx([-1.0, -1.0])
    assert t["ambiguous"].all() and r.meta["orders"]["ambiguous_entry_bars"] == 2


def test_fill_bar_that_touches_the_stop_is_a_stop_not_a_target_and_is_counted():
    # filled at 110, same bar low 89 <= 90: stop assumed first even though the high also reached the 150 target
    r = run(LONG, day("2025-01-14", {2: (100, 160, 89, 100)}))
    row = r.trades.iloc[0]
    assert row["reason"] == "stop" and row["r"] == pytest.approx(-1.0) and row["ambiguous"]
    assert r.meta["orders"]["ambiguous_entry_bars"] == 1 and r.meta["orders"]["stop_and_target_same_bar"] == 1


def test_fill_bar_that_does_not_touch_the_stop_is_not_ambiguous():
    r = run(LONG, day("2025-01-14", {2: (100, 151, 99, 150)}))
    assert r.trades.iloc[0]["reason"] == "target" and not r.trades.iloc[0]["ambiguous"]
    assert r.meta["orders"]["ambiguous_entry_bars"] == 0


def test_a_gap_fill_is_never_ambiguous_even_if_the_same_bar_then_hits_the_stop():
    r = run(LONG, day("2025-01-14", {2: (112, 113, 89, 95)}))  # filled at the open 112, then falls through 90
    row = r.trades.iloc[0]
    assert row["entry"] == 112.0 and row["reason"] == "stop" and not row["ambiguous"]


def test_flat_time_closes_open_legs_at_the_last_bar_and_later_bars_do_not_trade():
    over = {2: (100, 111, 99, 105), 21: (105, 106, 104, 106), 22: (106, 160, 80, 100), 23: (100, 200, 50, 100)}
    r = run(LONG, day("2025-01-14", over))
    row = r.trades.iloc[0]
    assert row["reason"] == "flat_time" and row["exit"] == 106.0  # close of the 21:00 bar (it contains 21:58 UTC)
    assert row["exit_time"] == pd.Timestamp("2025-01-14 21:00", tz="UTC")
    assert row["r"] == pytest.approx(-0.2)  # (106 - 110) / 20


def test_unfilled_orders_are_cancelled_at_flat_time_even_if_price_runs_after():
    r = run(BOTH, day("2025-01-14", {22: (100, 150, 50, 100), 23: (100, 200, 10, 100)}))
    assert r.trades.empty
    assert r.meta["orders"]["legs_cancelled_unfilled"] == 2 and r.meta["orders"]["days_placed"] == 1


def test_flat_time_is_dst_aware_16_58_new_york():
    def drift(date: str) -> pd.DataFrame:  # fill at hour 1, then every bar closes at 112 + 0.1 * hour
        over = {h: (112 + 0.1 * h,) * 4 for h in range(2, 24)} | {1: (100, 111, 99, 105)}
        return day(date, over)

    df = pd.concat([drift("2025-03-07"), drift("2025-03-10")]).sort_index()  # Mar 9 2025 is the US clock change
    t = run(LONG, df).trades
    assert len(t) == 2
    assert t["exit_time"].tolist() == [pd.Timestamp("2025-03-07 21:00", tz="UTC"),   # EST: 16:58 = 21:58 UTC
                                       pd.Timestamp("2025-03-10 20:00", tz="UTC")]   # EDT: 16:58 = 20:58 UTC
    assert t["exit"].round(2).tolist() == [114.1, 114.0] and (t["reason"] == "flat_time").all()


def test_levels_are_read_from_the_last_closed_bar_not_the_bar_that_opens_at_placement():
    # entry level = "high": the placement bar (00:00) has high 500, the last closed bar (previous 23:00) has high 108
    spec = mk({**LONG, "long": {"entry": "high", "stop": "low"}})
    df = day("2025-01-14", {0: (105, 109, 104, 108)})
    df.loc[df.index[0], ["open", "high", "low", "close"]] = (100, 108, 99, 105)  # previous day's 23:00 bar
    row = engine.run(spec, df, "COMEX:GC1!").trades.iloc[0]
    assert row["entry"] == 108.0 and row["stop"] == 99.0  # not 109 / 104 (the 00:00 bar, which closes after placement)


def test_when_guard_skips_the_day():
    # `when` is read on the sampling bar (Monday 23:00 for Tuesday's orders), so weekday there is 0
    r = run({**LONG, "when": "weekday('UTC') == 2"}, day("2025-01-14", {3: (100, 111, 99, 108)}))
    assert r.trades.empty and r.meta["orders"]["days_skipped_when"] == 1
    assert len(run({**LONG, "when": "weekday('UTC') == 0"}, day("2025-01-14", {3: (100, 111, 99, 108)})).trades) == 1


def test_costs_are_charged_on_both_sides():
    spec = mk(LONG)
    spec.costs = {"fee_pct": 0.1, "slippage_bps": 10}
    r = engine.run(spec, day("2025-01-14", {3: (100, 111, 99, 108), 5: (108, 151, 108, 150)}), "COMEX:GC1!")
    row = r.trades.iloc[0]
    entry = 110 * 1.001  # buy stop pays 10 bps; the 2R target is measured from this fill, then the exit pays 10 bps
    assert row["entry"] == pytest.approx(entry) and row["exit"] == pytest.approx((entry + 2 * (entry - 90)) * 0.999)
    assert row["r"] < 2.0  # slippage on both fills and fees on both sides all cost R


def test_equity_marks_open_legs_and_ends_at_cash():
    r = run(LONG, day("2025-01-14", {2: (100, 111, 99, 105), 3: (105, 120, 105, 120)}))
    assert r.equity.iloc[3] == pytest.approx(10_000 + 5 * (105 - 110))  # hour 2 (row 0 is the previous 23:00): qty 5, close 105
    assert r.equity.iloc[4] == pytest.approx(10_000 + 5 * (120 - 110))
    assert r.equity.iloc[-1] == pytest.approx(10_000 + r.trades["pnl"].sum()) and not r.equity.isna().any()


def test_spec_without_orders_gives_identical_trades_to_before():
    """Numbers were measured on the engine before stop-order mode existed (same spec, same synthetic data)."""
    spec = StrategySpec(name="golden", path=None, market="crypto", symbols=["SYNTH:golden"], timeframe="1h",
                        start=None, end=None, indicators={"f": "ema(close, 10)"},
                        long=Side(rules=["crosses_above(close, f)"]), short=Side(rules=["crosses_below(close, f)"]),
                        exit={"stop": {"type": "atr", "mult": 1.5}, "target": {"type": "rr", "value": 2},
                              "time_stop_bars": 40},
                        risk={"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 100},
                        costs={"fee_pct": 0.1, "slippage_bps": 5})
    r = engine.run(spec, synthetic("golden", "1h", n=1500), "SYNTH:golden")
    t = r.trades
    assert len(t) == 82 and r.meta == {}
    assert round(t["pnl"].sum(), 4) == -3450.3814 and round(t["r"].sum(), 4) == -41.6667
    assert t["reason"].value_counts().to_dict() == {"stop": 65, "target": 15, "time_stop": 2}
    assert round(float(r.equity.iloc[-1]), 4) == 6549.6186


@pytest.mark.parametrize("bad", [
    {**BOTH, "bogus": 1}, {**BOTH, "place_at": "24:30"}, {**BOTH, "flat_at": "5pm"}, {**BOTH, "flat_tz": "Mars/Base"},
    {**BOTH, "long": {"entry": "110"}}, {"place_at": "00:00", "flat_at": "16:58"}])
def test_bad_orders_config_is_rejected(bad):
    with pytest.raises(ValueError):
        parse(bad)


def test_yaml_with_only_orders_loads(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text("name: T\nmarket: commodity\nsymbols: [COMEX:GC1!]\ntimeframe: 1h\norders:\n  place_at: '00:00'\n"
                 "  flat_at: '16:58'\n  flat_tz: America/New_York\n  long: {entry: day_high(), stop: day_low()}\n")
    spec = load_spec(p)
    assert spec.long is None and spec.short is None and spec.raw["orders"]["flat_tz"] == "America/New_York"


def test_day_high_day_low_reset_at_local_midnight():
    from edgewise.strategies.expr import Evaluator

    df = day("2025-01-14", {3: (100, 105, 95, 100), 10: (100, 103, 98, 100)})
    hi, lo = Evaluator(df).eval("day_high()"), Evaluator(df).eval("day_low()")
    assert hi.iloc[0] == 100 and hi.iloc[3] == 100 and hi.iloc[4] == 105 and hi.iloc[-1] == 105  # row 0: previous UTC day
    assert lo.iloc[4] == 95 and lo.iloc[-1] == 95 and np.isfinite(lo).all()
    ny = Evaluator(df).eval("day_high('America/New_York')")  # 03:00 UTC is still Jan 13 in New York, 10:00 UTC is Jan 14
    assert ny.iloc[4] == 105 and ny.iloc[-1] == 103

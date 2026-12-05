"""The soft time stop (exit on the first close in profit after N bars) and the 2026-11-25 grading caps."""
import pandas as pd
import pytest

from edgewise.backtest import engine
from edgewise.backtest.grade import grade_result
from edgewise.strategies.spec import load_spec, trade_kind

SPEC = """name: Soft Stop Test
market: crypto
symbols: [SYNTH:demo]
timeframe: 1d
long:
  rules:
    - close > 0
exit:
  stop: {type: percent, value: 50}
  target: {type: none}
  soft_time_stop_bars: 3
  time_stop_bars: 10
costs: {fee_pct: 0, slippage_bps: 0, lot_size: 0}
"""


def bars(closes):
    idx = pd.date_range("2026-01-01", periods=len(closes), freq="D", tz="UTC")
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1000.0})


def first_trade(tmp_path, closes, **exit_):
    p = tmp_path / "s.yaml"
    p.write_text(SPEC, encoding="utf-8")
    spec = load_spec(p)
    spec.exit.update(exit_)
    return engine.run(spec, bars(closes), "SYNTH:demo").trades.iloc[0]


def test_soft_stop_waits_for_a_close_in_profit(tmp_path):
    # entry at bar 1's open (100); bars 1-4 close under it, bar 5 closes above: exit at bar 6's open
    t = first_trade(tmp_path, [100, 100, 99, 98, 97, 101, 102, 103, 104, 105, 106, 107, 108])
    assert t["reason"] == "soft_time_stop" and t["exit"] == 102 and t["bars"] == 6


def test_hard_time_stop_still_applies(tmp_path):
    t = first_trade(tmp_path, [100] + [90] * 14)  # never back in profit
    assert t["reason"] == "time_stop" and t["bars"] == 11


def test_kind_from_yaml_or_timeframe():
    assert trade_kind({"kind": "bagger"}, "1d") == "bagger"
    assert trade_kind({}, "1d") == "swing" and trade_kind({}, "1h") == "intraday" and trade_kind({"kind": "x"}, "1w") == "swing"


GATES = {k: {"threshold": 1, "value": 1, "pass": True} for k in
         ("min_trades", "min_profit_factor", "max_drawdown_pct", "min_expectancy_r", "min_oos_to_is_ratio", "must_survive_2x_costs")}
OOS = {"expectancy_r": 0.5, "trades": 120, "profit_factor": 2.0, "max_drawdown_pct": -10}


def single(rs, win_pct=12.0):
    """120 OOS trades with these R values (entry 100, qty 1, so pnl = win_pct on a win)."""
    trades = [{"entry_time": 10, "r": r, "pnl": win_pct if r > 0 else -1.0, "entry": 100.0, "qty": 1.0} for r in rs]
    return {"spec": "strategies/none.yaml", "tf": "1d", "cut": 0, "trades": trades, "gates": GATES, "verdict": "iterate",
            "stats": {"oos": OOS, "is": {"expectancy_r": 0.5}, "x2": {"expectancy_r": 0.2}}}


def test_single_test_that_lives_on_three_trades_is_capped_at_c():
    g = grade_result(single([20, 20, 20] + [-0.5] * 117))
    assert g["grade"] == "C" and g["reasons"][0].startswith("Capped at C: depends on its best 3 trades")
    # a bagger may live on a few trades, but its wins must be baggers: +150% clears the +100% minimum, +12% does not
    assert grade_result(single([20, 20, 20] + [-0.5] * 117, win_pct=150.0), kind="bagger")["grade"] == "A"
    assert grade_result(single([20, 20, 20] + [-0.5] * 117), kind="bagger")["grade"] == "B"


def test_small_wins_cap_at_b_and_spread_wins_keep_a():
    assert grade_result(single([1.0] * 120, win_pct=12.0))["grade"] == "A"  # swing (1d), +12% average win
    g = grade_result(single([1.0] * 120, win_pct=4.0))
    assert g["grade"] == "B" and "under your +10% minimum for a swing trade" in g["reasons"][0]
    assert grade_result(single([1.0] * 120, win_pct=4.0), kind="intraday")["grade"] == "A"  # +4% clears 3%


def test_batch_carried_by_a_few_stocks_is_capped_at_c():
    b = {"batch": True, "mode": "swing", "gates": GATES, "verdict": "iterate",
         "stats": {"oos": OOS, "is": {"expectancy_r": 0.5}, "x2": {"expectancy_r": 0.2}},
         "summary": {"positive_share_pct": 38.1, "median_expectancy_r": -0.49, "pooled_avg_win_pct": 39.1}}
    g = grade_result(b)
    assert g["grade"] == "C" and "carried by a few stocks" in g["reasons"][0] and g["kind"] == "swing"
    b["summary"] |= {"positive_share_pct": 62.0, "median_expectancy_r": 0.1}
    assert grade_result(b)["grade"] == "A"


def test_clustered_rule_ignores_win_rate_but_catches_one_stock_carrying_all():
    from edgewise.backtest.grade import clustered
    # 200 stocks, one trade each, 30% win at +4R: a trend profile the old "half the stocks positive" rule capped
    trend = {f"S{i}": [4.0 if i % 10 < 3 else -1.0] for i in range(200)}
    c = clustered(trend)
    assert c["exp_r"] == pytest.approx(0.5) and c["p05_r"] > 0 and c["without_top_r"] > 0
    # the same pooled +0.5R, but all of it from 3 stocks
    lucky = {f"S{i}": [-1.0] for i in range(197)} | {"A": [100.0], "B": [100.0], "C": [97.0]}
    c = clustered(lucky)
    assert c["exp_r"] == pytest.approx(0.5) and c["without_top_r"] < 0

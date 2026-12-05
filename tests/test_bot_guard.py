"""The forward bot's own management of its open positions: partial, break-even, SL+, trail (D-135)."""
from __future__ import annotations

from edgewise.backtest.engine import Costs
from edgewise.forwardtest import broker

FREE = Costs(0.0, 0.0, 0.0, 0.0, 0.0)
GUARD = {"partials": [[1.0, 33]], "breakeven_at_r": 1.0, "lock": [[2.0, 1.0]], "trail": [2.5, 1.0]}


def _pos(bot: bool, **kw) -> dict:
    p = {"id": "t", "symbol": "BINANCE:BTCUSDT", "market": "crypto", "side": "long", "type": "market",
         "entry": 100.0, "stop": 90.0, "target": 150.0, "qty": 3.0, "lots": None, "margin": 300.0, "risk": 30.0,
         "dist": 10.0, "entry_fee": 0.0, "opened": 0.0, "fill_bar": 0.0, "cursor": 60.0, "closing": None,
         "high": 100.0, "low": 100.0, "setup": {"bot": {"run": "r"}} if bot else {}}
    return p | kw


def _walk(p: dict, rows: list[tuple[float, ...]]) -> dict:
    state = broker._blank() | {"accounts": {"crypto": {"start": 100_000.0, "realized": 0.0, "peak": 100_000.0}}}
    state["positions"].append(p)
    broker._walk_position(state, p, rows, 60, 10_000.0, FREE, guard=GUARD)
    return state


def test_a_bot_trade_takes_a_third_at_1r_then_its_stop_sits_at_break_even():
    rows = [(60.0, 100.0, 111.0, 99.0, 110.0), (120.0, 110.0, 112.0, 99.0, 100.0)]
    state = _walk(_pos(True), rows)
    (t,) = state["trades"]
    assert t["reason"] == "stop" and len(t["parts"]) == 1
    assert abs(t["r"] - 0.33) < 1e-9  # 33% at +1R, the rest at the entry: a loser turned into +0.33R


def test_sl_plus_and_the_trail_only_move_the_stop_towards_profit():
    p = _pos(True)
    _walk(p, [(60.0, 100.0, 121.0, 100.0, 120.0)])
    assert p["stop"] == 110.0  # +2.1R reached: SL+ to +1R
    _walk(p, [(120.0, 120.0, 130.0, 119.0, 129.0)])
    assert p["stop"] == 120.0  # +3R reached: 1R behind the best price
    _walk(p, [(180.0, 129.0, 129.5, 121.0, 122.0)])
    assert p["stop"] == 120.0  # a lower best never pulls it back


def test_a_position_not_placed_by_the_bot_keeps_its_own_stop():
    p = _pos(False)
    state = _walk(p, [(60.0, 100.0, 111.0, 99.0, 110.0), (120.0, 110.0, 112.0, 99.0, 100.0)])
    assert state["positions"] == [p] and p["stop"] == 90.0 and "guard" not in p


def test_a_trend_trade_without_a_target_rides_on_its_own_stop():
    p = _pos(True, target=None)
    _walk(p, [(60.0, 100.0, 121.0, 100.0, 120.0)])
    assert p["stop"] == 90.0 and "guard" not in p


def test_a_position_that_was_in_profit_before_the_guard_keeps_its_stop_until_it_gets_there_again():
    p = _pos(True, high=112.0)                       # +1.2R before the guard existed, back at the entry now
    state = _walk(p, [(60.0, 100.0, 101.0, 99.0, 100.0)])
    assert state["positions"] == [p] and p["stop"] == 90.0
    _walk(p, [(120.0, 100.0, 111.0, 99.0, 110.0)])   # +1.1R again, now under the guard: a third off, stop to entry
    assert len(p["parts"]) == 1 and p["stop"] == 100.0


def test_the_bot_never_sizes_a_trade_above_the_risk_its_strategy_was_tested_at(tmp_path, monkeypatch):
    from edgewise.forwardtest import bot
    (tmp_path / "s.yaml").write_text("risk: {risk_per_trade_pct: 0.55}\n", encoding="utf-8")
    monkeypatch.setattr(bot, "ROOT", tmp_path)
    monkeypatch.setattr(bot, "cap", lambda: 1.0)
    cfg = {"risk_pct": {"high": 1.0, "medium": 0.6, "low": 0.3}}
    assert bot.risk_for("high", cfg, "s.yaml") == 0.55
    assert bot.risk_for("low", cfg, "s.yaml") == 0.3
    assert bot.risk_for("high", cfg, "limit:intraday") == 1.0     # a limit plan has no strategy


def test_a_strategy_with_an_entry_block_is_left_out_of_live_scans(tmp_path, monkeypatch):
    from edgewise.screener import hunt
    (tmp_path / "strategies").mkdir()
    for name, extra in (("a", ""), ("b", "entry: {limit: {at: 0.5, within_bars: 3}}\n")):
        (tmp_path / "strategies" / f"{name}.yaml").write_text(
            f"name: {name}\nmarket: crypto\ntimeframe: 1d\nstatus: backtesting\n{extra}", encoding="utf-8")
    monkeypatch.setattr(hunt, "ROOT", tmp_path)
    assert [s["name"] for s in hunt.strategies_for("crypto", [])] == ["a"]

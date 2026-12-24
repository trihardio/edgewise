"""A strategy's own exits on paper (forwardtest/exits.py) and the levels of a setup's market order. Made-up bars, no
network, never the real ledger."""

from __future__ import annotations

import copy
import math
from contextlib import contextmanager

import numpy as np
import pandas as pd
import pytest
import yaml

from lemma.backtest import engine
from lemma.backtest.engine import Costs
from lemma.forwardtest import broker, exits
from lemma.strategies.spec import Side, load_spec

H = 3_600
T = H * 480_000  # an hour's start
SYM = "BINANCE:AAAUSDT.P"
SPEC = "strategies/mine.yaml"
BASE = {
    "name": "Mine", "market": "crypto", "symbols": [SYM], "timeframe": "1h", "status": "backtesting", "kind": "intraday",
    "long": {"rules": ["close > open"]}, "short": None,
    "exit": {"stop": {"type": "percent", "value": 5}, "target": {"type": "none"}, "exit_when": "close < 90"},
}


def spec_of(**changes):
    d = copy.deepcopy(BASE)
    d["exit"] |= changes.pop("exit", {})
    return d | changes


@pytest.fixture
def world(monkeypatch, tmp_path):
    """`minutes`: the broker's bars. `hours`: the strategy's bars, with 60 flat ones before the trade."""
    (tmp_path / "strategies").mkdir()

    class W:
        path = tmp_path / "ledger" / "paper.json"

        def __init__(self):
            self.fail: Exception | None = None
            self.reads = 0
            self.use(SYM, 100.0)

        def use(self, symbol, px):
            self.symbol, self.px = symbol, px
            self.minutes = [(T - 60, px, px, px, px)]
            self.hours = [(T + H * k, px, px * 1.005, px * 0.995, px) for k in range(-60, 0)]

        def save_spec(self, d):
            (tmp_path / SPEC).write_text(yaml.safe_dump(d))

        def add(self, k, *prices):
            """Hour `k` after T as one strategy bar, and as broker bars at each of `prices` from its start."""
            for m, px in enumerate(prices):
                self.minutes.append((T + H * k + 60 * m, px, px, px, px))
            self.hours.append((T + H * k, prices[0], max(prices), min(prices), prices[-1]))

        def place(self, side="long", **plan):
            up = 1 if side == "long" else -1
            r = self.px / 20
            su = {"spec": SPEC, "tf": plan.pop("tf", "1h"), "strategy": "Mine",
                  "plan": {"entry": self.px, "stop": self.px - r * up, "targets": [self.px + 2 * r * up], "target_note": None} | plan}
            return broker.place_setups([{"symbol": self.symbol, "side": side, "setup": su}], T - 30, self.path)[0]

        def read(self, hours, minutes=0):
            return broker.snapshot(T + H * hours + 60 * minutes, self.path)

    w = W()

    def load(symbol, tf, start, *a):
        w.reads += 1
        if w.fail:
            raise w.fail
        df = pd.DataFrame(w.hours, columns=["t", "open", "high", "low", "close"])
        df.index = pd.to_datetime(df.pop("t"), unit="s", utc=True)
        return df.assign(volume=1_000.0).astype(float)

    monkeypatch.setattr(exits, "ROOT", tmp_path)
    monkeypatch.setattr(exits, "load_ohlcv", load)
    monkeypatch.setattr(broker, "STORE", w.path)
    monkeypatch.setattr(broker, "bars", lambda s, since, now: ([r for r in w.minutes if since <= r[0] <= now], 60))
    monkeypatch.setattr(broker, "_setup", lambda *a: None)
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0, "idx": 100_000_000.0})
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)
    w.save_spec(spec_of())
    return w


# ── the levels and the size of a setup's market order ────────
@pytest.mark.parametrize("side", ["long", "short"])
def test_the_risk_stays_as_sized_when_the_price_moves_before_the_order_and_again_before_the_fill(world, side):
    up = 1 if side == "long" else -1
    world.minutes[-1] = (T - 60, *[100.0 - up] * 4)  # 0.2R back towards the stop when the order is placed
    assert world.place(side)["ok"]
    order = broker.load(world.path)["orders"][0]
    assert order["stop"] == pytest.approx(100 - 6 * up) and order["target"] == pytest.approx(100 + 9 * up)
    assert order["qty"] * 5 <= 1_000 + 1e-6  # 1% of the account over the planned 5 points, not over the 4 that were left
    world.add(0, 100.0 - 3 * up, 100.0 - 3 * up)  # and 0.4R further before it fills
    p = world.read(0, 2)["positions"][0]
    assert abs(p["entry"] - p["stop"]) == pytest.approx(5) and abs(p["target"] - p["entry"]) == pytest.approx(10)
    assert p["risk"] <= 1_000 + 1e-6 and p["init"]["stop"] == p["stop"] and p["risk"] == pytest.approx(p["qty"] * 5)


def test_the_leverage_drops_at_the_fill_when_the_stop_would_come_after_liquidation(world):
    assert world.place()["ok"]
    before = broker.load(world.path)["orders"][0]["leverage"]
    world.add(0, 12.0)  # the same 5-point stop is now 42% away, past where the order's leverage would be liquidated
    p = world.read(0, 1)["positions"][0]
    assert 1 <= p["leverage"] < before and (p["liquidation"] is None or p["stop"] > p["liquidation"])
    assert p["margin"] == pytest.approx(p["qty"] * p["entry"] / p["leverage"])


@pytest.mark.parametrize(("price", "said"), [(101.3, "past the entry"), (98.7, "back towards the stop")])
def test_the_paper_buttons_refuse_a_price_far_from_the_plan_both_ways(world, price, said):
    world.minutes[-1] = (T - 60, price, price, price, price)
    out = world.place()
    assert not out["ok"] and said in out["error"] and not broker.load(world.path)["orders"]


def test_an_order_by_hand_keeps_its_own_prices_and_has_no_strategy_exits(world):
    assert broker.place(SYM, "long", "market", 95.0, 110.0, now=T - 30, path=world.path)["ok"]
    world.add(0, 97.0)
    p = world.read(0, 1)["positions"][0]
    assert (p["stop"], p["target"], p["exits"]) == (95.0, 110.0, None)


def test_a_limit_plan_keeps_its_own_prices_and_has_no_strategy_exits(world):
    su = {"spec": SPEC, "tf": "1h", "order": "limit", "expires": T + 9 * H,
          "plan": {"entry": 98.0, "stop": 94.0, "targets": [108.0]}}
    assert broker.place_setups([{"symbol": SYM, "side": "long", "setup": su}], T - 30, world.path)[0]["ok"]
    world.add(0, 99.0, 97.0)
    p = world.read(0, 2)["positions"][0]
    assert (p["stop"], p["target"], p["exits"]) == (94.0, 108.0, None)


def test_a_deleted_strategys_setup_is_refused_but_an_all_coins_plan_is_not(world):
    (exits.ROOT / SPEC).unlink()
    out = world.place()
    assert not out["ok"] and "deleted" in out["error"]
    assert exits.freeze("limit:intraday", "1h", world.path) is None


# ── no target ────────────────────────────────────────────────
def test_a_strategy_without_a_target_is_not_sold_at_2r(world):
    assert world.place(target_note="2R shown for reference")["ok"]
    world.add(0, 100.0, 100.0)
    world.add(1, 125.0, 150.0)  # 10R
    p = world.read(1, 2)["positions"][0]
    assert p["target"] is None and p["init"]["target"] is None and p["upnl"] > 0


def test_reversing_a_trade_without_a_target_gives_one_without_a_target(world):
    assert world.place(target_note="2R shown for reference")["ok"]
    world.add(0, 100.0, 100.0)
    pid = world.read(0, 2)["positions"][0]["id"]
    assert broker.reverse(pid, T + 150, world.path)["ok"]
    order = broker.load(world.path)["orders"][0]
    assert order["side"] == "short" and order["target"] is None and order["stop"] == pytest.approx(105, abs=0.05)


# ── the two clocks ───────────────────────────────────────────
def test_the_exit_rule_waits_for_the_strategys_own_close_and_sells_at_the_next_open(world):
    world.save_spec(spec_of(exit={"exit_when": "close < 99", "stop": {"type": "percent", "value": 5}}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 98.0, 100.0)  # under 99 on the way, not at the hour's close
    world.add(1, 100.0, 98.5)         # the hour closes under 99
    assert len(world.read(1, 59)["positions"]) == 1
    world.add(2, 98.7, 120.0)
    tr = world.read(2, 2)["trades"][0]
    assert tr["reason"] == "exit_rule" and tr["closed"] == T + 2 * H
    assert tr["exit"] == pytest.approx(98.7 * (1 - 0.001))  # that bar's open, less the slippage


def test_stop_moves_wait_for_the_strategys_close_but_a_partial_fills_at_once(world):
    man = {"partials": [{"at_r": 1, "pct": 30}], "breakeven_at_r": 1, "lock": [{"at_r": 2, "to_r": 1}]}
    world.save_spec(spec_of(exit={"manage": man}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 106.0, 101.0)  # past 1R inside the hour: the partial fills, the stop stays
    p = world.read(0, 3)["positions"][0]
    entry = p["entry"]
    assert p["qty"] == pytest.approx(0.7 * p["qty0"]) and p["parts"][0]["price"] == pytest.approx(106.0)
    assert p["stop"] == pytest.approx(entry - 5) and p["margin"] == pytest.approx(p["qty"] * entry / p["leverage"])
    world.add(1, 104.0, 111.0, 108.0)  # the first hour has closed: break-even; now past 2R
    p = world.read(1, 3)["positions"][0]
    assert p["stop"] == pytest.approx(entry * (1 + 0.001 + 0.002))  # both fees (0.05%) and both sides' slippage (0.10%)
    world.add(2, 107.0, 104.0)         # SL+ to 1R (about 105.1), which the second minute opens under
    tr = world.read(2, 2)["trades"][0]
    assert tr["stop"] == pytest.approx(entry + 5) and tr["reason"] == "stop"
    assert tr["exit"] == pytest.approx(104.0 * (1 - 0.001)) and tr["r"] > 0.7
    assert tr["qty"] == pytest.approx(p["qty0"]) and "booked" not in tr and "qty0" not in tr


def test_a_partials_profit_counts_once_in_the_open_profit_and_in_the_result(world):
    world.save_spec(spec_of(exit={"manage": {"partials": [{"at_r": 1, "pct": 50}]}}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 106.0, 106.0)
    p = world.read(0, 3)["positions"][0]
    assert p["upnl"] == pytest.approx(p["booked"]["pnl"] + p["qty"] * (106.0 - p["entry"]) - p["entry_fee"])
    assert broker.load(world.path)["accounts"]["crypto"]["realized"] == 0  # it joins the account when the rest closes
    broker.close(p["id"], T + 200, world.path)
    world.add(1, 106.0)
    snap = world.read(1, 1)
    tr = snap["trades"][0]
    assert snap["accounts"]["crypto"]["realized"] == pytest.approx(tr["pnl"]) and tr["r"] == pytest.approx(tr["pnl"] / tr["risk"])


@pytest.mark.parametrize(("exit_", "reason", "hour"), [
    ({"time_stop_bars": 3}, "time_stop", 3),
    ({"soft_time_stop_bars": 2}, "soft_time_stop", 2),
    ({"manage": {"take_early": {"long": "close > 100.5", "min_r": 0.1}}}, "early_profit", 1),
])
def test_time_stops_and_early_profit(world, exit_, reason, hour):
    world.save_spec(spec_of(exit=exit_))
    assert world.place(target_note="none")["ok"]
    for k in range(5):
        world.add(k, 100.0, 101.0)
    tr = world.read(4, 2)["trades"][0]
    assert (tr["reason"], tr["closed"]) == (reason, T + hour * H)


# ── what can go wrong ────────────────────────────────────────
def test_editing_or_deleting_the_strategy_does_not_change_an_open_trade(world):
    world.save_spec(spec_of(exit={"time_stop_bars": 2}))
    assert world.place(target_note="none")["ok"]
    world.save_spec(spec_of(exit={"time_stop_bars": 50}))
    (exits.ROOT / SPEC).unlink()
    for k in range(4):
        world.add(k, 100.0, 100.0)
    tr = world.read(3, 2)["trades"][0]
    assert (tr["reason"], tr["closed"]) == ("time_stop", T + 2 * H)


def test_unreadable_bars_hold_the_trade_at_the_close_but_its_stop_still_works_before_it(world):
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 100.0)
    world.add(1, 94.0, 94.0)  # under the stop, after a close that could not be read
    world.fail = RuntimeError("no bars")
    snap = world.read(1, 2)
    assert len(snap["positions"]) == 1 and "no bars" in snap["errors"][SYM]
    world.fail = None
    assert world.read(1, 2)["trades"][0]["reason"] == "stop"


def test_a_stop_before_the_unread_close_still_closes_the_trade(world):
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 94.0)
    world.fail = RuntimeError("no bars")
    assert world.read(1, 2)["trades"][0]["reason"] == "stop"


def test_a_late_strategy_bar_is_waited_for(world):
    """The broker's bars go on, but the closed hour has not arrived yet: the exit must still be taken at its open."""
    world.save_spec(spec_of(exit={"time_stop_bars": 1}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 100.0)
    late = world.hours.pop()
    world.minutes += [(T + H, 101.0, 101.0, 101.0, 101.0), (T + H + 60, 103.0, 103.0, 103.0, 103.0)]
    assert len(world.read(1, 2)["positions"]) == 1
    world.hours.append(late)
    tr = world.read(1, 3)["trades"][0]
    assert tr["closed"] == T + H and tr["exit"] == pytest.approx(101.0 * (1 - 0.001))


def test_the_strategys_bars_are_read_once_a_bar_not_at_every_check(world):
    assert world.place(target_note="none")["ok"]
    world.add(0, *[100.0] * 59)
    for m in range(1, 59):
        world.read(0, m)
    assert world.reads == 0
    world.add(1, *[100.0] * 30)
    for m in range(29):
        world.read(1, m)
    assert world.reads == 1


def test_the_position_from_before_this_change_still_has_only_its_stop_and_target(world):
    world.save_spec(spec_of(exit={"time_stop_bars": 1}))
    assert world.place()["ok"]
    world.add(0, 100.0, 100.0)
    world.read(0, 2)
    state = broker.load(world.path)
    for k in ("exits", "dist"):
        state["positions"][0].pop(k)
    broker.save(state, world.path)
    for k in range(1, 4):
        world.add(k, 100.0, 100.0)
    assert len(world.read(3, 2)["positions"]) == 1 and world.reads == 0


# ── what the independent review found (2026-11-30) ────────────
IDX = "IDX:BBRI"


def test_one_failed_read_does_not_lose_a_stocks_exit(world):
    """Finding 1: the trade was walked on to its stop (-1.48R) when its rule had already sold at the open after hour 1."""
    world.use(IDX, 1_000.0)
    world.save_spec(spec_of(exit={"exit_when": "close < 990"}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 1_000.0, 1_000.0)
    assert len(world.read(0, 2)["positions"]) == 1
    world.add(1, 1_000.0, 980.0)
    world.add(2, 1_030.0, 1_030.0)
    world.add(3, 940.0, 940.0)
    world.add(4, 940.0, 940.0)
    world.fail = RuntimeError("no bars")
    for minute in (0, 1, 2):
        snap = world.read(5, minute)
        assert len(snap["positions"]) == 1 and "no bars" in snap["errors"][IDX]
    world.fail = None
    tr = world.read(5, 3)["trades"][0]  # the next read, not 15 minutes later
    assert (tr["reason"], tr["closed"]) == ("exit_rule", T + 2 * H) and tr["exit"] > 1_000 and tr["r"] > 0


def test_an_exit_that_cannot_be_decided_is_not_marked_as_read(world, monkeypatch):
    world.use(IDX, 1_000.0)
    world.save_spec(spec_of(exit={"exit_when": "close < 990"}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 1_000.0, 980.0)
    world.add(1, 1_000.0, 1_000.0)
    real = exits.build_signals
    monkeypatch.setattr(exits, "build_signals", lambda *a: 1 / 0)
    assert "division" in world.read(3)["errors"][IDX]
    monkeypatch.setattr(exits, "build_signals", real)
    assert world.read(3, 1)["trades"][0]["reason"] == "exit_rule"


def test_a_stocks_stop_moves_only_on_prices_from_before_its_bar_closed(world):
    """Finding 5: the high of minute 65 moved the stop for the hour that had ended at minute 60."""
    world.use(IDX, 1_000.0)
    world.save_spec(spec_of(exit={"manage": {"breakeven_at_r": 1}, "exit_when": "close < 1"}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 1_000.0, 1_040.0, 1_010.0)
    world.minutes += [(T + H + 60 * m, p, p, p, p)
                      for m, p in [(0, 1_010.0), (5, 1_065.0), *((k, 1_000.0) for k in range(6, 26))]]
    # looked at just before the close (so the old code next read the strategy's bars at minute 74) and just after it
    for hour, minute in ((0, 59), (1, 7), (1, 15)):
        assert len(world.read(hour, minute)["positions"]) == 1
    p = world.read(1, 25)["positions"][0]
    assert p["high"] >= 1_065 and p["stop"] == p["init"]["stop"]  # hour 1 has not closed, so its high moves nothing yet


def test_a_timeframe_paper_cannot_run_refuses_only_that_setup(world):
    """Finding 2: the order was accepted, and then every read of the ledger raised."""
    out = world.place(tf="8h")
    assert not out["ok"] and "8h" in out["error"]
    assert world.place()["ok"] and world.read(0)["orders"]


def test_close_works_while_the_strategys_bars_cannot_be_read(world):
    """Finding 8."""
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 100.0)
    pid = world.read(0, 2)["positions"][0]["id"]
    world.add(1, 101.0, 101.0)
    world.fail = RuntimeError("no bars")
    broker.close(pid, T + H + 70, world.path)
    world.add(2, 102.0)
    tr = world.read(2, 1)["trades"][0]
    assert (tr["reason"], tr["closed"]) == ("manual", T + 2 * H)


def test_a_stop_before_close_was_pressed_still_counts_during_an_outage(world):
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 100.0)
    pid = world.read(0, 2)["positions"][0]["id"]
    world.add(1, 94.0, 101.0)
    world.fail = RuntimeError("no bars")
    broker.close(pid, T + H + 70, world.path)
    world.add(2, 102.0)
    assert world.read(2, 1)["trades"][0]["reason"] == "stop"


def test_reverse_never_leaves_both_sides_open_during_an_outage(world):
    """Finding 8: the close waited for the bars and the new order did not, so a long and a short were both open."""
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 100.0)
    pid = world.read(0, 2)["positions"][0]["id"]
    world.add(1, 101.0, 101.0)
    world.fail = RuntimeError("no bars")
    assert broker.reverse(pid, T + H + 70, world.path)["ok"]
    world.add(2, 102.0)
    snap = world.read(2, 1)
    assert [p["side"] for p in snap["positions"]] == ["short"] and snap["trades"][0]["reason"] == "manual"


@pytest.mark.parametrize(("qty", "ref", "dist", "fill"), [(59_900, 500.0, 4.0, 505.0), (458_200, 60.0, 0.9, 61.0), (10_000, 500.0, 6.0, 500.0)])
def test_an_idx_stop_is_always_a_valid_price_under_the_fill_and_within_the_sized_risk(qty, ref, dist, fill):
    """Finding 6: rounded up to the entry, the stop left a trade with no risk and no R, and a loss above its size."""
    anchor = {"entry": ref, "dist": dist, "target": 2 * dist}
    stop, target = broker._around(ref, "long", anchor, "idx")
    state = {"positions": []}
    order = {"id": "o", "symbol": IDX, "market": "idx", "side": "long", "type": "market", "qty": qty, "lots": qty // 100,
             "stop": stop, "target": target, "ref": ref, "created": 0.0, "anchor": anchor}
    p = broker._open(state, order, 0.0, fill, Costs(0.15, 0.25, 0.0, 100.0))
    tick = broker.idx_tick(p["stop"])
    assert p["stop"] <= fill - broker.idx_tick(p["stop"]) and abs(p["stop"] / tick - round(p["stop"] / tick)) < 1e-9
    assert 0 < p["risk"] <= qty * (ref - stop) + 1e-6
    assert p["qty"] == p["lots"] * 100 and p["margin"] == pytest.approx(p["qty"] * fill)


def test_the_holding_limits_follow_the_market_and_a_short_keeps_its_exit_rule(tmp_path):
    """Finding 7: the Screener writes US stocks as US:AAPL, which batch.market_of takes for IDX."""
    days = pd.date_range("2026-01-05", periods=10, freq="B", tz="UTC")
    idx = pd.DatetimeIndex([d + pd.Timedelta(hours=14.5 + h) for d in days for h in range(7)])
    df = pd.DataFrame({"close": 100.0}, index=idx)
    spec = exits.StrategySpec(name="s", path=None, market="us", symbols=["US:AAPL"], timeframe="1h", start=None, end=None,
                              indicators={}, long=None, short=Side(rules=["close < open"]),
                              exit={"time_stop_bars": None, "exit_short_when": "close > 101"}, risk={}, costs="market",
                              raw={"kind": "intraday"})
    got = [exits._as_tested(spec, {"symbol": s, "market": "us", "exits": {"tf": "1h"}}, df) for s in ("US:AAPL", "NASDAQ:AAPL")]
    # opened before 2026-12-25, so without its own `limits`: 15 and 5 days of 7 bars
    assert [(g.exit["time_stop_bars"], g.exit["soft_time_stop_bars"]) for g in got] == [(105, 35)] * 2
    own = exits._as_tested(spec, {"symbol": "US:AAPL", "market": "us", "exits": {"tf": "1h", "limits": [10, None]}}, df)
    assert (own.exit["time_stop_bars"], own.exit["soft_time_stop_bars"]) == (70, None)  # the limits it was opened with win
    kept = [exits.freeze(f"strategies/{f}.yaml", tf, tmp_path / "paper.json")["limits"]  # what a trade opened now carries
            for f, tf in (("idx-intraday-opening-range-break-v3", "1h"), ("idx-recovery-leaders", "1d"))]
    assert kept == [[15, 5], [126, 105]]
    assert all(g.short is spec.short and g.exit["exit_short_when"] == "close > 101" for g in got)
    forex = exits._as_tested(spec, {"symbol": "FX:EURUSD", "market": "forex", "exits": {"tf": "1h"}}, df)
    assert forex is spec


def test_a_limit_plan_of_a_deleted_strategy_can_still_be_opened(world):
    """Finding 9: limit plans work as they did before."""
    (exits.ROOT / SPEC).unlink()
    su = {"spec": SPEC, "tf": "1h", "order": "limit", "expires": T + 9 * H,
          "plan": {"entry": 98.0, "stop": 94.0, "targets": [108.0]}}
    assert broker.place_setups([{"symbol": SYM, "side": "long", "setup": su}], T - 30, world.path)[0]["ok"]


def test_a_closed_trade_shows_the_margin_of_its_whole_size(world):
    """Finding 10."""
    world.save_spec(spec_of(exit={"manage": {"partials": [{"at_r": 1, "pct": 50}]}}))
    assert world.place(target_note="none")["ok"]
    world.add(0, 100.0, 100.0)
    margin = world.read(0, 2)["positions"][0]["margin"]
    world.add(1, 106.0, 94.0)
    tr = world.read(1, 2)["trades"][0]
    assert len(tr["parts"]) == 1 and tr["margin"] == pytest.approx(margin) and "margin0" not in tr


# ── the same trades as the backtest ──────────────────────────
PLANS = {
    "plain": {"exit_when": "close < ema(close, 20)"},
    "time stop": {"time_stop_bars": 12, "exit_when": None},
    "soft time stop": {"soft_time_stop_bars": 5, "time_stop_bars": 30, "exit_when": None},
    "target": {"target": {"type": "rr", "value": 2}, "exit_when": None, "time_stop_bars": 40},
    "partials, break-even, SL+": {"exit_when": None, "time_stop_bars": 40, "manage": {
        "partials": [{"at_r": 1, "pct": 33}, {"at_r": 2, "pct": 33}], "breakeven_at_r": 1, "lock": [{"at_r": 2, "to_r": 1}]}},
    "trail": {"exit_when": None, "time_stop_bars": 60, "manage": {"trail": {"length": 14, "mult": 2, "after_r": 1}}},
    "early": {"exit_when": None, "time_stop_bars": 60, "manage": {
        "take_early": {"long": "rsi(close, 14) > 65", "short": "rsi(close, 14) < 35", "min_r": 0.5}}},
}


@pytest.mark.parametrize("plan", PLANS)
@pytest.mark.parametrize("side", ["long", "short"])
def test_paper_and_the_backtest_agree_on_every_trade(monkeypatch, tmp_path, plan, side):
    """Walked on the strategy's own bars, paper makes the engine's trades: the same exit, at the same time, for the same
    R. Two rules differ on purpose and are left out: paper checks only the stop on the fill bar, and its targets and
    partials are limit orders without slippage (so this runs without any)."""
    rng = np.random.default_rng(11)
    n = 1_500
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.012, n)))
    open_ = np.r_[100.0, close[:-1]]
    wick = np.abs(rng.normal(0, 0.004, (2, n)))
    df = pd.DataFrame({"open": open_, "high": np.maximum(open_, close) * (1 + wick[0]),
                       "low": np.minimum(open_, close) * (1 - wick[1]), "close": close, "volume": 1_000.0},
                      index=pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC"))
    df.attrs["symbol"] = SYM
    exit_ = {"stop": {"type": "atr", "length": 14, "mult": 2}, "target": {"type": "none"}} | PLANS[plan]
    if side == "short" and exit_.get("exit_when"):
        exit_["exit_short_when"] = exit_.pop("exit_when").replace("<", ">")
    rules = {"rules": ["close > ema(close, 20) and prev(close, 1) <= prev(ema(close, 20), 1)"]}
    if side == "short":
        rules = {"rules": ["close < ema(close, 20) and prev(close, 1) >= prev(ema(close, 20), 1)"]}
    d = spec_of() | {"long": rules if side == "long" else None, "short": rules if side == "short" else None, "exit": exit_}
    (tmp_path / "strategies").mkdir()
    (tmp_path / SPEC).write_text(yaml.safe_dump(d))
    ledger = tmp_path / "paper.json"
    monkeypatch.setattr(exits, "ROOT", tmp_path)
    monkeypatch.setattr(exits, "load_ohlcv", lambda *a: df.copy())
    costs = Costs(0.05, 0.05, 0.0, 0.0, 0.01)
    frozen = exits.freeze(SPEC, "1h", ledger)
    probe = {"symbol": SYM, "market": "crypto", "exits": frozen}
    spec = exits._as_tested(load_spec(tmp_path / SPEC), probe, df)
    spec.risk = {"initial_equity": 10_000, "risk_per_trade_pct": 1.0, "max_position_pct": 100}
    trades = engine.run(spec, df, SYM, costs=costs).trades
    t = df.index.as_unit("s").asi8.astype(float)
    rows = list(zip(t, df["open"], df["high"], df["low"], df["close"], strict=True))
    compared, seen = 0, set()
    for _, x in trades[trades["reason"] != "end_of_data"].iterrows():
        i = df.index.get_loc(x["entry_time"])
        dist = abs(x["entry"] - x["stop"])
        up = 1 if side == "long" else -1
        best = df["high"].iloc[i] if up == 1 else df["low"].iloc[i]
        first = min([p[0] for p in frozen["partials"]] + ([2.0] if exit_["target"]["type"] == "rr" else []) + [math.inf])
        if up * (best - x["entry"]) >= first * dist:
            continue  # its target or first partial was reachable on the fill bar
        target = 2 * dist if exit_["target"]["type"] == "rr" else None
        order = {"id": "o", "symbol": SYM, "market": "crypto", "side": side, "type": "market", "qty": float(x["qty"]),
                 "lots": None, "stop": x["stop"], "target": None, "ref": x["entry"], "created": t[i],
                 "anchor": {"entry": float(x["entry"]), "dist": dist, "target": target},
                 "exits": copy.deepcopy(frozen), "leverage": 1.0, "tier": {}}
        state = {"accounts": {"crypto": {"start": 1e4, "realized": 0.0, "peak": 1e4}}, "orders": [], "positions": [], "trades": []}
        p = broker._open(state, order, t[i], float(x["entry"]), costs)
        now = t[-1] + H
        known = exits.check(p, now, ledger)
        broker._walk_position(state, p, rows[i:], H, now, costs, known)
        assert state["trades"], (plan, x["entry_time"])
        got = state["trades"][0]
        want = "stop" if x["reason"] == "stop_gap" else x["reason"]
        assert (got["reason"], got["closed"]) == (want, x["exit_time"].timestamp()), (plan, x["entry_time"])
        assert got["exit"] == pytest.approx(x["exit"]) and got["r"] == pytest.approx(x["r"], abs=1e-6)
        assert len(got.get("parts") or []) == x["partials"]
        compared += 1
        seen.add(got["reason"])
    assert compared >= 15, (plan, compared)
    need = {"plain": "exit_rule", "time stop": "time_stop", "soft time stop": "soft_time_stop", "target": "target",
            "early": "early_profit"}.get(plan, "stop")
    assert need in seen, (plan, seen)


def test_the_strategys_bars_are_read_once_and_before_the_ledger_is_locked(world, monkeypatch):
    world.save_spec(spec_of(exit={"exit_when": "close < 99"}))
    assert world.place()["ok"]
    world.add(0, 100.0, 98.5)
    world.add(1, 98.7)
    world.reads, inside, lock = 0, [], broker._locked

    @contextmanager
    def locked(path):
        with lock(path):
            before = world.reads
            yield
            inside.append(world.reads - before)

    monkeypatch.setattr(broker, "_locked", locked)
    assert world.read(1, 1)["trades"][0]["reason"] == "exit_rule"
    assert world.reads == 1 and inside == [0]

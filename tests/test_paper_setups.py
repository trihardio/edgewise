"""The Screener setup kept with a paper trade (forwardtest/setups.py) and the popup's Paper buttons (broker.place_setups):
no network."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from edgewise.forwardtest import broker, setups
from edgewise.screener import scan, today

T = 60 * 16_666_667
SPEC = "strategies/mine.yaml"
YAML = """
name: Mine
market: crypto
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
long:
  rules:
    - close > open      # the last candle closed up
    - volume > 0
  confluences:
    min_score: 1
    items:
      - {name: Above the 5-bar average, when: "close > sma(close, 5)", weight: 1}
exit:
  stop: {type: pct, value: 5}
  target: {type: rr, value: 2}
"""


def row(symbol="BINANCE:AAAUSDT.P", stop=95.0, side="long", **kw):
    return {"symbol": symbol, "name": symbol, "side": side, "strategy": "Mine", "spec": SPEC, "strategy_grade": "B",
            "tf": "1h", "fired": True, "met": 2, "total": 3, "grade": "B", "risk": "medium", "rr": 2.0,
            "missing": ["Above the 5-bar average"], "why": ["Strategy grade B"], "flags": {"trend": True},
            "plan": {"entry": 100.0, "stop": stop, "targets": [110.0], "tps": [], "manage": None}, **kw}


@pytest.fixture
def world(monkeypatch, tmp_path):
    (tmp_path / "strategies").mkdir()
    (tmp_path / SPEC).write_text(YAML)
    monkeypatch.setattr(setups, "ROOT", tmp_path)
    monkeypatch.setattr(broker.exits, "ROOT", tmp_path)
    monkeypatch.setattr(today, "DIR", tmp_path / "today")
    monkeypatch.setattr(scan, "JOBS", tmp_path / "jobs")
    rows: dict[str, list[tuple[float, ...]]] = {}

    def fake_bars(symbol, since, now):
        if symbol == "BINANCE:DOWNUSDT.P":
            raise RuntimeError("provider down")
        return [r for r in rows.get(symbol, []) if since <= r[0] <= now], 60

    monkeypatch.setattr(broker, "bars", fake_bars)
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)
    return rows, tmp_path / "paper.json"


def log(rows, at, job="a" * 12, kind="intraday"):
    today.record({"job_id": job}, {"market": "crypto", "kind": kind, "venue": "all", "rows": rows}, at)


def test_a_hand_placed_trade_is_matched_by_its_stop_to_an_earlier_scan(world):
    log([row()], T - 600)
    log([row(grade="D")], T + 60)  # a later scan cannot be why the trade was taken
    s = setups.find("BYBIT:AAAUSDT.P", "long", 95.1, T)  # the same coin on the other venue, stop within 0.2%
    assert s["how"] == "matched" and s["seen"] == T - 600 and s["grade"] == "B" and s["strategy"] == "Mine"
    assert [(c["name"], c["ok"], c["note"]) for c in s["conditions"]] == [
        ("close > open", True, "the last candle closed up"), ("volume > 0", True, None), ("Above the 5-bar average", False, None)]
    assert setups.find("BINANCE:AAAUSDT.P", "long", 90.0, T)["how"] == "possible"  # another stop: never evidence
    assert setups.find("BINANCE:AAAUSDT.P", "short", 95.0, T) is None
    assert setups.find("BINANCE:AAAUSDT.P", "long", 95.0, T + 7 * 3600) is None  # over 6 hours after both scans


def test_conditions_are_unknown_when_the_strategy_changed_or_the_log_is_old(world):
    assert setups.conditions(SPEC, "long", None, 3) is None  # a log from before `missing` was kept
    assert setups.conditions(SPEC, "long", ["a rule that is gone"], 3) is None
    assert setups.conditions(SPEC, "long", [], 4) is None
    assert setups.conditions("strategies/deleted.yaml", "long", [], 3) is None


def test_paper_buttons_open_every_setup_and_one_failure_never_stops_the_rest(world):
    rows, path = world
    for coin in ("AAA", "BBB"):
        rows[f"BINANCE:{coin}USDT.P"] = [(T - 60, 100, 101, 99, 100)]
    log([row(), row("BINANCE:BBBUSDT.P"), row("BINANCE:DOWNUSDT.P")], T - 600)
    keys = [{"symbol": f"BINANCE:{c}USDT.P", "spec": SPEC, "side": "long"} for c in ("DOWN", "AAA", "BBB", "GONE")]
    found = setups.rows_for(keys, None, T - 30)
    assert [f and f["symbol"] for f in found] == [*[k["symbol"] for k in keys[:3]], None]
    out = broker.place_setups([f for f in found if f], now=T - 30, path=path)
    assert [r["ok"] for r in out] == [False, True, True] and "provider down" in out[0]["error"]
    orders = broker.load(path)["orders"]
    assert [(o["stop"], o["target"], o["setup"]["how"]) for o in orders] == [(95, 110, "recorded")] * 2
    again = broker.place_setups([f for f in found if f][1:2], now=T - 20, path=path)
    assert [c["id"] for c in again[0]["refused"]] == ["duplicate"]


def test_buttons_use_the_scan_on_screen_not_a_newer_one(world):
    log([row(stop=95.0)], T - 600, job="a" * 12)
    log([row(stop=97.0)], T - 60, job="b" * 12)
    key = [{"symbol": "BINANCE:AAAUSDT.P", "spec": SPEC, "side": "long"}]
    assert setups.rows_for(key, "a" * 12, T)[0]["setup"]["plan"]["stop"] == 95.0
    assert setups.rows_for(key, None, T)[0]["setup"]["plan"]["stop"] == 97.0


def test_position_keeps_its_first_levels_and_its_best_and_worst_price(world):
    rows, path = world
    sym = "BINANCE:AAAUSDT.P"
    rows[sym] = [(T - 60, 100, 101, 99, 100)]
    log([row()], T - 600)
    broker.place(sym, "long", "market", stop=95, target=110, now=T - 30, path=path)
    rows[sym] += [(T, 100, 102, 98, 101), (T + 60, 101, 106, 100, 105)]
    broker.snapshot(now=T + 130, path=path)
    broker.amend(broker.load(path)["positions"][0]["id"], stop=99, now=T + 130, path=path)
    p = broker.load(path)["positions"][0]
    assert (p["high"], p["low"], p["stop"], p["init"]["stop"], broker.first_stop(p)) == (106, 98, 99, 95, 95)
    rows[sym].append((T + 180, 105, 109, 98, 99))  # the bar that stops it out: its 109 may have printed afterwards
    t = broker.snapshot(now=T + 300, path=path)["trades"][0]
    assert t["reason"] == "stop" and t["high"] == 106 and t["setup"] == {
        "how": "matched", "strategy": "Mine", "spec": SPEC, "tf": "1h", "grade": "B", "watch_only": None}


def test_an_old_ledger_gets_its_setups_its_extremes_and_the_new_balance(world, monkeypatch):
    """Positions from before this was kept: linked once, their bars read again from the fill, the balance a deposit."""
    rows, path = world
    sym = "BINANCE:AAAUSDT.P"
    log([row()], T - 600)
    old = {"id": "x1", "symbol": sym, "market": "crypto", "side": "long", "qty": 10, "lots": None, "type": "market",
           "entry": 100.0, "entry_fee": 1.0, "opened": T, "fill_bar": T, "cursor": T + 120, "stop": 97.0,  # moved up
           "target": 110.0, "risk": 50.0, "currency": "USDT", "closing": None}
    path.write_text(json.dumps({"v": 1, "accounts": {"crypto": {"start": 10_000.0, "realized": -250.0, "peak": 10_100.0}},
                                "orders": [], "positions": [old], "trades": []}))
    rows[sym] = [(T, 100, 107, 98, 101), (T + 60, 101, 102, 100, 101), (T + 120, 101, 103, 100, 102)]
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0})
    snap = broker.snapshot(now=T + 200, path=path)
    p = broker.load(path)["positions"][0]
    assert (p["high"], p["low"]) == (107, 98)
    assert broker.first_stop(p) == 95 and p["setup"]["how"] == "matched"  # by the first stop, not the moved one
    acct = snap["accounts"]["crypto"]
    assert (acct["start"], acct["realized"], acct["peak"]) == (100_000, -250, 100_100)
    assert broker.book(broker.load(path), T)["drawdown_pct"]["crypto"] == pytest.approx(0.35, abs=0.01)  # 350 off the peak


# ── a strategy's buy stop (entry.stop, D-164) on paper ───────
IDX = "IDX:BBRI"
IDX_SPEC = "strategies/breakout.yaml"


def jkt(day, hour=0, minute=0):
    return datetime(2026, 12, day, hour, minute, tzinfo=ZoneInfo("Asia/Jakarta")).timestamp()  # 1 December 2026: a Tuesday


def breakout(path, now):
    """What the Paper button and the bot send for a daily IDX buy-stop setup that fired on the 1 December bar (high
    4,000): the order waits at 4,010, with the signal's stop 200 below it and its target 400 above."""
    (path.parent / IDX_SPEC).write_text(YAML.replace("market: crypto", "market: idx").replace("BINANCE:BTCUSDT", IDX)
                                        .replace("timeframe: 1h", "timeframe: 1d")
                                        .replace("exit:", "entry:\n  stop: {within_bars: 2}\nexit:"))
    r = row(IDX, spec=IDX_SPEC, tf="1d", plan={"entry": 4010.0, "stop": 3810.0, "targets": [4410.0], "tps": [], "manage": None,
                                               "entry_stop": {"within_bars": 2, "bar_time": jkt(1)}})
    return [{"symbol": IDX, "side": "long", "setup": setups.record(r, now - 60, "swing", "recorded")}]


def quiet(day):
    return (jkt(day, 9), 3990, 4000, 3980, 3990)  # a session that never reaches 4,010


def test_a_buy_stop_setup_waits_at_its_price_and_fills_when_a_bar_trades_through(world):
    rows, path = world
    rows[IDX] = [(jkt(1, 15, 59), 3990, 4000, 3980, 3990)]
    out = broker.place_setups(breakout(path, jkt(2, 8, 50)), now=jkt(2, 8, 50), path=path)
    assert out[0]["ok"], out
    (o,) = broker.load(path)["orders"]
    assert (o["type"], o["price"], o["stop"], o["target"]) == ("stop", 4010, 3810, 4410)
    assert o["sessions"] == {"after": "2026-12-01", "n": 2, "from": jkt(1)} and o["exits"]

    rows[IDX] += [(jkt(2, 9), 3995, 4005, 3990, 4000), (jkt(2, 9, 1), 4000, 4030, 4000, 4020)]
    (p,) = broker.snapshot(now=jkt(2, 9, 5), path=path)["positions"]
    assert p["type"] == "stop" and p["entry"] == broker.slipped(4010.0, True, broker.costs(IDX, "idx"), "idx") >= 4010
    assert 0 < p["entry"] - p["stop"] <= 200 and 390 <= p["target"] - p["entry"] <= 400  # the signal's distances, from the fill
    assert p["exits"]["file"].endswith(".yaml")  # the strategy's own exits run on it


def test_a_buy_stop_lives_its_sessions_counted_from_the_bars_so_a_holiday_costs_none(world):
    rows, path = world
    rows[IDX] = [(jkt(1, 15, 59), 3990, 4000, 3980, 3990)]
    broker.place_setups(breakout(path, jkt(2, 8, 50)), now=jkt(2, 8, 50), path=path)
    rows[IDX] += [quiet(3), quiet(4)]  # no bar on 2 December: the exchange was shut
    assert broker.snapshot(now=jkt(4, 17), path=path)["orders"], "its second session has only just ended"
    rows[IDX].append((jkt(7, 9), 4100, 4120, 4090, 4100))  # the third session opens above it: too late
    snap = broker.snapshot(now=jkt(7, 9, 5), path=path)
    assert not snap["orders"] and not snap["positions"]
    assert broker.load(path)["unfilled"][-1]["reason"] == "expired"


def test_a_buy_stop_placed_in_its_last_session_still_ends_with_it(world):
    rows, path = world
    rows[IDX] = [(jkt(1, 15, 59), 3990, 4000, 3980, 3990), quiet(2), quiet(3)]
    out = broker.place_setups(breakout(path, jkt(3, 9, 30)), now=jkt(3, 9, 30), path=path)
    assert out[0]["ok"], out
    rows[IDX].append((jkt(4, 9), 4000, 4050, 4000, 4040))
    snap = broker.snapshot(now=jkt(4, 9, 5), path=path)
    assert not snap["orders"] and not snap["positions"]


def test_a_buy_stop_plan_whose_sessions_have_passed_is_refused(world):
    rows, path = world
    rows[IDX] = [(jkt(1, 15, 59), 3990, 4000, 3980, 3990), quiet(2), quiet(3), (jkt(4, 9), 4020, 4030, 4015, 4025)]
    out = broker.place_setups(breakout(path, jkt(4, 9, 30)), now=jkt(4, 9, 30), path=path)
    assert not out[0]["ok"] and "run out" in out[0]["error"]
    assert not broker.load(path)["orders"]


def test_a_buy_stop_already_traded_through_goes_in_at_market_unless_it_is_too_late(world):
    rows, path = world
    rows[IDX] = [(jkt(1, 15, 59), 3990, 4000, 3980, 3990), (jkt(2, 9), 4000, 4035, 4000, 4030)]  # 0.1R past 4,010
    out = broker.place_setups(breakout(path, jkt(2, 9, 30)), now=jkt(2, 9, 30), path=path)
    assert out[0]["ok"], out
    (o,) = broker.load(path)["orders"]
    assert o["type"] == "market" and o["anchor"]["entry"] == 4010 and o["stop"] == 3830  # its levels move with the price

    late = path.with_name("late.json")
    rows[IDX].append((jkt(2, 9, 31), 4090, 4100, 4090, 4100))  # 0.45R past it
    out = broker.place_setups(breakout(late, jkt(2, 9, 40)), now=jkt(2, 9, 40), path=late)
    assert not out[0]["ok"] and "Too late" in out[0]["error"]


def test_the_scan_log_keeps_the_buy_stop_so_a_later_paper_click_is_never_a_market_order(world):
    """The Paper button reads the log once the scan's job file is gone (setups.rows_for)."""
    wait = {"within_bars": 2, "bar_time": jkt(1)}
    log([row(IDX, spec=IDX_SPEC, tf="1d", plan={"entry": 4010.0, "stop": 3810.0, "targets": [4410.0], "entry_stop": wait})], T - 600)
    (found,) = setups.rows_for([{"symbol": IDX, "spec": IDX_SPEC, "side": "long"}], None, T)
    assert found["setup"]["plan"]["entry_stop"] == wait


def test_the_paper_answer_says_which_order_was_placed_so_the_message_can_say_buy_stop(world):
    rows, path = world
    rows[IDX] = [(jkt(1, 15, 59), 3990, 4000, 3980, 3990)]
    (waits,) = broker.place_setups(breakout(path, jkt(2, 8, 50)), now=jkt(2, 8, 50), path=path)
    assert (waits["ok"], waits["type"], waits["price"]) == (True, "stop", 4010)

    through = path.with_name("through.json")
    rows[IDX].append((jkt(2, 9), 4000, 4035, 4000, 4030))  # already past 4,010: bought at market
    (now_,) = broker.place_setups(breakout(through, jkt(2, 9, 30)), now=jkt(2, 9, 30), path=through)
    assert (now_["ok"], now_["type"], now_["price"]) == (True, "market", None)

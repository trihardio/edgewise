"""The forward-test brief (forwardtest/brief.py): periods, loss reviews, strategy verdicts and the saved files. No network."""
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma.backtest import grade
from lemma.forwardtest import brief, broker
from lemma.screener import today

KL = ZoneInfo("Asia/Kuala_Lumpur")
GATES = {"min_days": 30, "min_trades": 30, "max_expectancy_gap_r": 0.3}
SPEC = "strategies/mine.yaml"


def at(day, h=0, m=0):
    return datetime(2026, 11, day, h, m, tzinfo=KL).timestamp()


def setup(how="matched", **kw):
    return {"how": how, "seen": at(27, 9), "kind": "intraday", "strategy": "Mine", "spec": SPEC, "tf": "1h",
            "strategy_grade": "B", "grade": "B", "risk": "medium", "rr": 2.0, "fired": True, "met": 3, "total": 3,
            "missing": [], "flags": {}, "why": [], "hold": None, "watch_only": False, "conditions": None,
            "plan": {"entry": 100.0, "stop": 95.0, "targets": [110.0], "tps": [], "manage": None, "target_note": None}, **kw}


def pos(id_, opened, **kw):
    return {"id": id_, "symbol": f"BINANCE:{id_.upper()}USDT.P", "market": "crypto", "side": "long", "qty": 10.0,
            "lots": None, "type": "market", "entry": 100.0, "entry_fee": 0.0, "opened": opened, "fill_bar": opened,
            "cursor": opened, "stop": 95.0, "target": 110.0, "risk": 50.0, "currency": "USDT", "closing": None,
            "leverage": 3, "high": 101.0, "low": 99.0, "setup": setup(), **kw}


def trade(id_, opened, closed, exit_, **kw):
    t = {**pos(id_, opened), "exit": exit_, "exit_fee": 0.0, "funding": 0.0, "closed": closed,
         "reason": "stop" if exit_ < 100 else "target", "pnl": 10 * (exit_ - 100), "r": (exit_ - 100) / 5}
    return t | {"high": max(101.0, exit_), "low": min(99.0, exit_)} | kw


@pytest.fixture
def world(monkeypatch, tmp_path):
    bars: dict[str, list[tuple[float, ...]]] = {}
    path = tmp_path / "paper.json"

    def fake(symbol, since, now):
        return [b for b in bars.get(symbol, []) if since <= b[0] <= now], 60

    monkeypatch.setattr(today, "_tz", lambda: KL)
    monkeypatch.setattr(broker, "bars", fake)
    monkeypatch.setattr(broker, "STORE", path)
    monkeypatch.setattr(broker.snapshot, "__defaults__", (None, path))
    monkeypatch.setattr(broker.load, "__defaults__", (path,))
    monkeypatch.setattr(brief.build, "__defaults__", (None, path))
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0})
    monkeypatch.setattr(brief, "DIR", tmp_path / "forwardtest")
    monkeypatch.setattr(brief, "_live", {})
    monkeypatch.setattr(grade, "kept_grades", list)

    def ledger(positions=(), trades=()):
        real = sum(t["pnl"] for t in trades)
        path.write_text(json.dumps({"v": 1, "accounts": {"crypto": {"start": 100_000.0, "realized": real, "peak": 100_000.0}},
                                    "orders": [], "positions": list(positions), "trades": list(trades)}))
    return bars, ledger, tmp_path


# ── periods ──────────────────────────────────────────────────
def test_periods_are_local_days_and_monday_weeks():
    assert brief.window("day", "2026-11-29")[1] - brief.window("day", "2026-11-29")[0] == 86_400
    for bad in (("day", "2026-W48"), ("week", "2026-11-29"), ("day", "../../x"), ("day", "2026-13-01"), ("year", "2026")):
        with pytest.raises(ValueError):
            brief.window(*bad)


def test_keys_follow_the_display_timezone(world):
    assert brief.window("week", "2026-W48") == (at(23), at(30))
    assert brief.key_for("day", at(29, 23, 59)) == "2026-11-29" and brief.key_for("day", at(30)) == "2026-11-30"
    assert brief.key_for("week", at(29, 23)) == "2026-W48" and brief.key_for("week", at(30)) == "2026-W49"


# ── loss reviews: each cause needs its own measurement ───────
def lost(**kw):
    return {"setup": setup(), "reason": "stop", "r": -1.0, "rr": 2.0, "best_r": 0.5, "late_r": 0.0, "cost_r": 0.05,
            "crowd": 0, "side": "long", "opened": at(27, 10), "after_r": None, "after_h": None, "btc_pct": None, **kw}


@pytest.mark.parametrize("cause, change", [
    ("manual", {"reason": "manual"}),
    ("stopped_early", {"after_r": 2.4, "after_h": 24}),
    ("gave_back", {"best_r": 1.2}),
    ("market", {"btc_pct": -1.5}),
    ("no_follow", {"best_r": 0.1}),
    ("late", {"late_r": 0.4}),
    ("costs", {"cost_r": 0.2}),
    ("weak", {"setup": setup(grade="D")}),
    ("crowd", {"crowd": 6}),
    ("no_setup", {"setup": None}),
])
def test_each_cause_comes_from_its_own_measurement(cause, change):
    rv = brief.review(lost(**change))
    assert rv["causes"] == [cause] and len(rv["wrong"]) == len(rv["improve"]) == 1
    assert (rv["conclusion"] == brief.CONCLUSION[cause]) == (cause not in ("weak", "crowd", "no_setup"))


def test_a_normal_loss_is_called_normal_and_unknowns_explain_nothing():
    rv = brief.review(lost())
    assert rv["causes"] == [] and rv["conclusion"] == "Nothing measured explains it: the stop did its job."
    rv = brief.review(lost(best_r=None, late_r=None, cost_r=None))
    assert rv["causes"] == []
    assert brief.review(lost(setup=setup(how="possible", grade="F")))["causes"] == ["no_setup"]  # not certain: not judged


def test_weak_setup_names_what_was_missing():
    su = setup(grade="D", fired=False, met=2, watch_only=True, conditions=[
        {"name": "close > open", "note": None, "kind": "rule", "ok": True}, {"name": "HTF bias up", "note": None, "kind": "confluence", "ok": False}])
    assert brief.review(lost(setup=su))["wrong"] == [
        "It was graded D, its strategy is retired, it had not fired (2 of 3 conditions). Missing: HTF bias up."]


# ── open positions ───────────────────────────────────────────
@pytest.mark.parametrize("status, change", [
    ("No price", {"r": None}), ("Overdue", {"held": 200_000}), ("Near stop", {"r": -0.8, "to_stop_r": 0.2}),
    ("Near target", {"r": 1.8, "to_target_r": 0.2}), ("Gave back", {"r": 0.68, "best_r": 3.6}),
    ("Working", {"r": 0.8, "best_r": 1.0}), ("Losing", {"r": -0.5}), ("Flat", {}),
])
def test_open_position_status(status, change):
    v = {"r": 0.0, "best_r": 0.2, "to_stop_r": 1.0, "to_target_r": 2.0, "rr": 2.0, "held": 3_600, "limit": 172_800, **change}
    assert brief.assess(v)[0] == status


def test_exit_steps_a_paper_order_cannot_do_are_named():
    su = setup()
    su["plan"]["tps"] = [{"r": 1.0, "pct": 50.0, "price": 105.0}, {"r": 2.0, "pct": 25.0, "price": 110.0}]
    assert "50% at 1R." in brief.exit_steps(su, 1.4) and brief.exit_steps(su, 0.9) is None and brief.exit_steps(None, 5) is None


# ── strategies ───────────────────────────────────────────────
def test_losing_needs_enough_trades_on_enough_days():
    s = {"closed": 10, "avg_r": -0.2}
    assert brief.judge(s, 3, 5, None, GATES)[0] == "losing"
    assert brief.judge(s, 2, 5, None, GATES)[0] == "early"  # ten trades in two bursts
    verdict, text = brief.judge({**s, "closed": 9}, 5, 5, None, GATES)
    assert verdict == "early" and "Losing so far" in text
    assert brief.judge({"closed": 0, "avg_r": None}, 0, 5, None, GATES)[0] == "waiting"


def test_forward_gates_compare_with_the_backtest():
    s, bt = {"closed": 30, "avg_r": 0.2}, {"expectancy_r": 0.6}
    assert brief.judge(s, 20, 31, bt, GATES)[0] == "below_backtest"
    assert brief.judge(s, 20, 31, {"expectancy_r": 0.4}, GATES)[0] == "passed"
    assert brief.judge(s, 20, 29, bt, GATES)[0] == "early"
    assert brief.judge(s, 20, 31, None, GATES)[0] == "no_backtest"


def test_backtest_is_never_another_markets_or_a_tuned_one():
    def res(id_, symbol, n, tf="1h"):
        return {"id": id_, "symbol": symbol, "tf": tf, "expectancy_r": 0.1, "trades": n, "grade": "C"}
    grades = [{"spec": SPEC, "results": [
        res("a", "US:SPY", 900), res("b", "Binance top 40 · 40 stocks", 200), res("c", "BINANCE:BTCUSDT", 100),
        res("mine-tuned__BINANCE-BTCUSDT__1h", "BINANCE:BTCUSDT", 500), res("d", "BINANCE:BTCUSDT", 800, "4h")]}]
    assert brief.backtest_of(grades, SPEC, "crypto", "1h")["id"] == "b"
    assert brief.backtest_of(grades, SPEC, "us", "1h")["id"] == "a"
    assert brief.backtest_of(grades, SPEC, "idx", "1h") is None


def test_a_past_period_counts_only_the_partials_taken_before_it_ended():
    """Review finding 3: the same period changed once a later partial was taken, and again once the trade closed."""
    parts = [{"t": 100.0, "price": 110.0, "qty": 3.0, "pnl": 29.0}, {"t": 200.0, "price": 120.0, "qty": 3.0, "pnl": 58.0}]
    still_open = {"qty": 4.0, "qty0": 10.0, "booked": {"pnl": 87.0}, "parts": parts}
    closed = {"qty": 10.0, "parts": parts}
    for x in (still_open, closed):
        assert brief._at(x, 50.0) == {"qty": 10.0, "parts": [], "banked": 0}
        assert brief._at(x, 150.0) == {"qty": 7.0, "parts": parts[:1], "banked": 29.0}
        assert brief._at(x, 900.0) == {"qty": 4.0, "parts": parts, "banked": 87.0}
    assert brief._at({"qty": 10.0}, 900.0) == {"qty": 10.0, "parts": [], "banked": 0}


def test_retired_strategy_says_why_and_a_deleted_one_is_not_an_error(monkeypatch, tmp_path):
    (tmp_path / "strategies").mkdir()
    (tmp_path / "strategies/old.yaml").write_text(
        "name: Old\nmarket: crypto\nsymbols: [BINANCE:BTCUSDT]\ntimeframe: 1h\n"
        "status: rejected   # 2026-11-28 (D-094): it lost out of sample\n"
        "long: {rules: ['close > open']}\nexit: {stop: {type: percent, value: 2}, time_stop_bars: 48}\n")
    monkeypatch.setattr(brief, "ROOT", tmp_path)
    f = brief.strategy_file("strategies/old.yaml")
    assert f["status"] == "rejected" and "D-094" in f["status_note"] and f["bars"] == 48
    assert brief.hold_limit(48, "1h", "crypto") == 172_800 and brief.hold_limit(48, "1h", "idx") is None
    assert brief.strategy_file("strategies/gone.yaml")["exists"] is False


# ── the whole brief ──────────────────────────────────────────
def test_a_past_day_is_rebuilt_as_it_stood_then(world):
    bars, ledger, _ = world
    # open at the end of the 28th; stopped out on the 29th: the 28th must not know
    later = trade("later", at(28, 10), at(29, 9), 95.0, high=108.0)
    bars[later["symbol"]] = [(at(28, 10), 100, 102, 98, 101), (at(28, 23), 101, 103, 100, 102), (at(29, 8), 102, 108, 94, 95)]
    ledger(trades=[trade("won", at(28, 9), at(28, 12), 110.0), later])
    b = brief.build("day", "2026-11-28", at(29, 18))
    assert b["final"] and [t["id"] for t in b["closed"]] == ["won"] and [v["id"] for v in b["open"]] == ["later"]
    v = b["open"][0]
    assert v["last"] == 102 and v["best_r"] == pytest.approx(0.6) and v["r"] == pytest.approx(0.4)
    assert b["summary"]["money"][0]["equity"] == pytest.approx(100_000 + 100 + 20)  # without the later loss
    assert b["strategies"][0]["closed"] == 1 and b["headline"].startswith("1 trade closed for +2.0R")


def test_losses_are_reviewed_with_bars_after_the_stop_then_kept(world):
    bars, ledger, tmp = world
    t = trade("aaa", at(27, 10), at(27, 12), 95.0)
    bars[t["symbol"]] = [(at(27, 12), 96, 130, 94, 95), (at(27, 15), 100, 111, 99, 110)]  # the exit bar's 130 is not "after"
    bars[brief.BTC] = [(at(27, 9, 59), 0, 0, 0, 100.0), (at(27, 11, 59), 0, 0, 0, 98.0)]
    ledger(trades=[t])
    rv = brief.build("day", "2026-11-27", at(27, 20))["closed"][0]["review"]
    assert rv["causes"] == ["stopped_early", "market"] and "+2.2R" in rv["wrong"][0] and "2.0%" in rv["wrong"][1]
    assert not (tmp / "forwardtest" / "reviews.json").exists()  # the 24 hours after the exit are not over
    brief.build("day", "2026-11-28", at(28, 13))
    assert json.loads((tmp / "forwardtest" / "reviews.json").read_text())["aaa"]["causes"] == rv["causes"]
    bars.clear()  # no more reads needed
    assert brief.build("week", "2026-W48", at(29, 1))["closed"][0]["review"]["causes"] == rv["causes"]


def test_a_strategy_that_keeps_losing_gets_a_request_and_uncertain_trades_do_not_count(world, monkeypatch):
    _, ledger, tmp = world
    (tmp / "strategies").mkdir()
    (tmp / "config").mkdir()
    (tmp / SPEC).write_text("name: Mine\nstatus: forward-testing\n")
    (tmp / "config" / "risk.yaml").write_text("forward_test_gates: {min_days: 30, min_trades: 30, max_expectancy_gap_r: 0.3}\n")
    monkeypatch.setattr(brief, "ROOT", tmp)
    bad = [trade(f"t{i}", at(24 + i % 4, 1 + i), at(24 + i % 4, 2 + i), 95.0) for i in range(10)]
    unsure = [trade(f"u{i}", at(25, 1), at(25, 2), 95.0, setup=setup(how="possible")) for i in range(5)]
    ledger(trades=bad + unsure)
    b = brief.build("week", "2026-W48", at(29))
    s = b["strategies"][0]
    assert (s["closed"], s["days"], s["verdict"]) == (10, 4, "losing") and b["summary"]["closed"] == 15
    assert "10 closed trades entered on 4 different days" in s["request"] and b["attention"][0].startswith("Mine: It keeps losing")
    ledger(trades=bad[:9])
    assert brief.build("week", "2026-W48", at(29))["strategies"][0]["request"] is None


def test_finished_periods_are_written_once_and_the_running_one_never(world):
    _, ledger, _ = world
    ledger(trades=[trade("aaa", at(27, 10), at(27, 12), 110.0)])
    assert brief.tick(at(28, 0, 5)) == ["day 2026-11-27"]
    assert brief.tick(at(28, 0, 10)) == []
    assert brief.get("day", "2026-11-28", now=at(28, 9)) is None  # nothing was open on the 28th
    assert brief.get("week", now=at(28, 9))["final"] is False
    assert [b["key"] for b in brief.saved()] == ["2026-11-27"]
    assert brief.tick(at(30, 0, 5)) == ["week 2026-W48"]
    assert brief.latest("week")["key"] == "2026-W48"
    with pytest.raises(ValueError):
        brief.get("day", "2026-12-25", now=at(30))


def test_routes(world):
    _, ledger, _ = world
    ledger()
    c = TestClient(api.app)
    assert c.get("/api/forward/briefs").json()["briefs"] == []
    assert c.get("/api/forward/brief?period=day&key=2026-11-01").status_code == 404
    assert c.get("/api/forward/brief?period=day&key=../x").status_code == 422
    assert c.get("/api/forward/brief?period=year").status_code == 422
    assert c.post("/api/paper/setups", json={"items": []}).status_code == 422
    bad = {"items": [{"symbol": "CSV:/etc/passwd", "spec": SPEC, "side": "long"}]}
    assert c.post("/api/paper/setups", json=bad).status_code == 422


def test_a_buy_stop_strategy_shows_how_many_of_its_orders_filled(monkeypatch):
    """A strategy entered on a buy stop (D-165): an order that runs out is no trade, so the brief says how many filled."""
    monkeypatch.setattr(grade, "kept_grades", list)
    monkeypatch.setattr(brief, "backtest_of", lambda *a: {"expectancy_r": 0.5, "symbol": "x", "trades": 99})
    monkeypatch.setattr(brief, "strategy_file", lambda s: {"exists": True, "status": None, "status_note": None,
                                                           "summary": None, "bars": None})
    su = setup(tf="1d", plan={"entry": 129.0, "stop": 120.0, "targets": [147.0], "entry_stop": {"within_bars": 2, "bar_time": at(3)}})

    def t(i, type_, r):
        return {"id": str(i), "market": "idx", "type": type_, "opened": at(4 + i), "r": r, "pnl": r, "setup": su}

    closed = [t(0, "stop", 2.0), t(1, "stop", -1.0), t(2, "market", 1.0)]  # the third was already through its price: bought at market
    opened = [t(3, "stop", None)]
    ended = [{"market": "idx", "type": "stop", "created": at(5), "reason": w, "setup": su} for w in ("expired", "cancelled")]
    (s,) = brief._strategies(closed, opened, {}, {}, at(20), ended)
    assert s["order"] == "market" and s["fills"] is None and s["backtest"] and s["closed"] == 3  # still judged against its backtest
    assert s["stop_fills"] == {"filled": 3, "expired": 1, "target": 0, "cancelled": 1, "dropped": 0,
                               "fill_pct": pytest.approx(75.0), "per_order_r": pytest.approx(1.0 / 3)}
    monkeypatch.setattr(brief, "strategy_file", lambda s: {"exists": True, "status": None, "status_note": None,
                                                           "summary": None, "bars": None})
    (plain,) = brief._strategies([t(2, "market", 1.0)], [], {}, {}, at(20), [])
    assert plain["stop_fills"] is None


def test_a_day_stays_ready_after_the_week_and_a_finished_one_never_waits(world, monkeypatch):
    _, ledger, _ = world
    ledger(trades=[trade("aaa", at(27, 10), at(27, 12), 110.0)])
    built = []
    real = brief.build
    monkeypatch.setattr(brief, "build", lambda period, *a, **k: built.append(period) or real(period, *a, **k))
    for period in ("day", "week", "day", "week"):
        assert brief.get(period, now=at(27, 13))["final"] is False
    assert built == ["day", "week"]
    brief.tick(at(28, 0, 5))
    monkeypatch.setattr(brief, "_lock", None)  # held while a brief is made: a saved one is read without it
    assert brief.get("day", "2026-11-27", now=at(28, 9))["final"] is True

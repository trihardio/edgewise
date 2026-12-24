"""The forward-testing bot (forwardtest/bot.py): what it offers, how it sizes, and when it must not trade. No network,
no AI and never the real ledger."""

from __future__ import annotations

import fcntl
import json
import threading
from datetime import datetime

import pytest

from lemma.forwardtest import bot, broker
from lemma.portfolio import risk
from lemma.screener import hunt, scan

CFG = {"min_rr": 2, "pick_share": 0.6, "max_picks": 20, "late_r": 0.25, "tiers": {"high": 5, "medium": 4},
       "risk_pct": {"high": 1.0, "medium": 0.6, "low": 0.3}, "limit_offer": 3}
ALL = dict.fromkeys(bot.CHECKS, True)


def row(coin="SOL", side="long", rr=2.0, fired=True, flags=None, grade="C", bar=1, score=50.0, venue="BINANCE"):
    up = 1 if side == "long" else -1
    return {"symbol": f"{venue}:{coin}USDT.P", "side": side, "strategy": "S", "spec": "strategies/none.yaml", "tf": "1h",
            "strategy_grade": grade, "grade": grade, "fired": fired, "rr": rr, "score": score, "bar_time": bar,
            "risk": "medium", "flags": ALL if flags is None else flags, "missing": [], "total": 3, "met": 3,
            "plan": {"entry": 100.0, "stop": 100.0 - 5 * up, "targets": [100.0 + 10 * up], "atr_pct": 2.0, "value_traded": 5e6}}


REAL_NOTICE_DUE = bot.notice_due


@pytest.fixture(autouse=True)
def _no_live_btc(monkeypatch):
    """The fast-bear gate (D-190) reads live BTC bars and notice_due live Binance notices: off here unless a test
    turns them on."""
    monkeypatch.setattr(bot, "fast_bear", lambda: False)
    monkeypatch.setattr(bot, "notice_due", lambda last, now: False)


def job(rows, kind="intraday", id_="a" * 12, coins=()):
    return {"job_id": id_, "kind": kind, "status": "done", "started": 1.0, "finished": 10_000.0,
            "result": {"rows": rows, "coins": list(coins), "scanned": 559, "universe": 559, "strategies": [{"name": "S"}]}}


def coin(name, long=50.0, short=None, bar=1, value=5e6, pump=False, flags=None):
    """A scan's `coins` entry: a limit plan's score for each side, or None for no plan."""
    def plan(side, score):
        up = 1 if side == "long" else -1
        return score is not None and {
            "entry": 100.0 - 2 * up, "stop": 100.0 - 4 * up, "targets": [100.0 + 2 * up], "level": "support", "zone": [97.0, 98.0],
            "rr": 2.0, "expires": 4e9, "cost_r": 0.1, "size_pct": 10.0, "grade": "F", "score": score, "risk": "medium",
            "why": [], "met": 6, "total": 6, "flags": ALL if flags is None else flags, "thesis": "t", "invalidation": "i", "against": "a"} or None
    return {"symbol": f"BINANCE:{name}USDT.P", "name": f"{name}USDT", "tf": "1h", "price": 100.0, "bar_time": bar,
            "value_traded": value, "pump": pump, "long": plan("long", long), "short": plan("short", short)}


class World:
    """Fake scans, prices, brief and agent."""

    def __init__(self):
        self.rows = [row("SOL"), row("ADA"), row("XRP", "short"), row("DOT"), row("BTC")]
        self.price, self.asked, self.started, self.busy, self.hook = 100.0, [], [], False, None
        self.status, self.coins, self.lid = "done", [], False
        self.reply = {"note": "ok", "picks": [{"id": i, "confidence": "high", "why": "w", "against": "a"} for i in (1, 2, 3)]}

    def ask(self, prompt, system, *, model):
        self.asked.append(prompt)
        if self.hook:
            self.hook()
        if isinstance(self.reply, Exception):
            raise self.reply
        return {"text": self.reply if isinstance(self.reply, str) else json.dumps(self.reply), "cost_usd": 0.01}


@pytest.fixture
def world(monkeypatch, tmp_path):
    w = World()
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "LEDGER", tmp_path / "paper.json")
    monkeypatch.setattr(broker, "STORE", tmp_path / "paper.json")  # the ledger lock sits beside it
    monkeypatch.setattr(bot, "config", lambda: CFG)
    monkeypatch.setattr(bot, "market_read", lambda: {"btc": "bull", "alts": "bull", "key": "2026-11-29"})
    monkeypatch.setattr(bot.setups, "conditions", lambda *a: None)
    monkeypatch.setattr(broker.exits, "freeze", lambda *a: None)  # these rows have no strategy file
    monkeypatch.setattr(broker, "bars", lambda s, since, now: ([], 60))
    monkeypatch.setattr(broker, "last_price", lambda s, now: w.price)
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0})
    monkeypatch.setattr(scan, "latest", lambda *a: None)
    monkeypatch.setattr(scan, "other_running", lambda *a: w.busy)
    monkeypatch.setattr(bot, "lid_closed", lambda: w.lid)  # never the test machine's own lid
    monkeypatch.setattr(scan, "start", lambda m, kind, v: w.started.append(kind) or "a" * 12)
    monkeypatch.setattr(scan, "get", lambda i: job(w.rows, coins=w.coins) | {"status": w.status, "error": "boom"})
    bot.save_settings(running=False, kinds=["intraday"])
    return w


def play(now=10_000.0):
    bot.save_settings(running=True, now=now)


def orders():
    return broker.load(bot.LEDGER)["orders"]


# ── size ─────────────────────────────────────────────────────
def test_risk_can_go_down_but_never_above_the_limit():
    args = ("BINANCE:SOLUSDT", "long", 100.0, 90.0, [120.0], 10_000.0)
    full, small, greedy = (risk.plan(*args, risk_pct=x) for x in (None, 0.3, 5.0))
    assert small["qty"] == pytest.approx(full["qty"] * 0.3)
    assert greedy["qty"] == full["qty"] and greedy["risk_per_trade_pct"] == full["risk_per_trade_pct"]
    for bad in (0, -1, float("nan")):
        with pytest.raises(ValueError):
            risk.plan(*args, risk_pct=bad)


def test_size_is_the_lower_of_confluence_and_confidence():
    assert [bot.size_of(n, "high", CFG) for n in (3, 4, 5, 6, 7)] == ["low", "medium", "high", "high", "high"]
    assert bot.size_of(7, "low", CFG) == "low" and bot.size_of(2, "high", CFG) == "low"
    assert bot.risk_for("high", {"risk_pct": {"high": 9}}) == bot.cap()


def test_the_real_config_is_ordered_and_within_the_limit():
    cfg = bot.yaml.safe_load((bot.ROOT / "config" / "screener.yaml").read_text())["forward_bot"]
    r = cfg["risk_pct"]
    assert 0 < r["low"] < r["medium"] < r["high"] <= bot.cap()
    assert 0 < cfg["pick_share"] < 1 and cfg["min_rr"] >= 2 and cfg["tiers"]["medium"] < cfg["tiers"]["high"] <= 7


def test_confluence_is_the_chart_checks_and_the_strategy_grade():
    assert [p["ok"] for p in bot.confluence(row())] == [True] * 7
    assert sum(p["ok"] for p in bot.confluence(row(grade="D"))) == 6
    assert sum(p["ok"] for p in bot.confluence(row(grade="D", flags={}))) == 0


def test_the_brief_is_recorded_but_never_picks_or_sizes(world, monkeypatch, tmp_path):
    """Its verdicts showed no edge, so a different read must not change the question, the picks or the sizes."""
    seen = []
    for i, read in enumerate(({"btc": "bear", "alts": "bear", "key": "k"}, None)):
        monkeypatch.setattr(bot, "market_read", lambda r=read: r)
        monkeypatch.setattr(bot, "DIR", tmp_path / f"bot{i}")
        monkeypatch.setattr(bot, "LEDGER", tmp_path / f"paper{i}.json")
        bot.save_settings(kinds=["intraday"])
        play()
        bot.tick(10_000.0, world.ask)
        assert bot.status()["runs"][0]["market"] == read
        assert all(o["setup"]["bot"]["market"] == read for o in orders())
        seen.append([(o["symbol"], o["qty"]) for o in orders()])
    assert len(seen[0]) == 3 and seen[0] == seen[1] and world.asked[0] == world.asked[1]


# ── what is offered and picked ───────────────────────────────
def test_only_new_fired_setups_at_2r_on_free_coins_are_offered():
    rows = [row("A"), row("B", fired=False), row("C", rr=1.9), row("D", rr=None), row("E", venue="BYBIT"), row("F", score=90)]
    judged = {bot.key_of(row("A"))}
    found, out = bot.candidates([job(rows)], judged, {"E"}, CFG)
    assert found == 5 and [c["row"]["symbol"] for c in out] == ["BINANCE:FUSDT.P"]
    assert bot.candidates([job([row("A", bar=2)])], judged, set(), CFG)[1]  # a new candle is a new setup


def test_many_but_never_all():
    assert [bot.max_picks(n, CFG) for n in (0, 1, 2, 5, 10, 37, 100)] == [0, 1, 1, 3, 6, 20, 20]


def test_the_answer_is_checked():
    cands = bot.candidates([job([row("A", score=9), row("B", score=8, flags={}), row("A", "short", score=7),
                                 row("C", score=6)])], set(), set(), CFG)[1]
    picks = [{"id": i, "confidence": c} for i, c in
             ((2, "high"), (1, "high"), (3, "high"), (4, "medium"), (4, "low"), (0, "high"), (9, "high"), (True, "high"),
              ("1", "high"), (1, "certain"), (2, ["high"]))] + ["junk", None]
    got, note = bot.parse("Sure:\n" + json.dumps({"note": " a\n b ", "picks": picks}), cands, 10, CFG)
    # one pick a coin, the biggest size first
    assert [(p["row"]["symbol"][8:9], p["row"]["side"], p["size"]) for p in got] == [
        ("A", "long", "high"), ("C", "long", "medium"), ("B", "long", "low")]
    assert note == "a b"
    assert len(bot.parse(json.dumps({"picks": picks}), cands, 1, CFG)[0]) == 1
    assert bot.parse('{"picks": []}', cands, 3, CFG) == ([], None)
    for bad in ("no idea", "", '{"note": "x"}', '{"picks": 3}', "[1]"):
        with pytest.raises(ValueError):
            bot.parse(bad, cands, 3, CFG)


# ── one trade a coin ─────────────────────────────────────────
@pytest.mark.parametrize(("a", "b", "same"), [
    ("BINANCE:SOLUSDT", "BINANCE:SOLUSDT.P", True),          # spot and perpetual
    ("BINANCE:SOLUSDT.P", "BYBIT:SOLUSDT.P", True),          # two exchanges
    ("BINANCE:PEPEUSDT", "BYBIT:1000PEPEUSDT.P", True),      # a contract of 1,000 coins
    ("BINANCE:1000SHIBUSDT.P", "BYBIT:SHIB1000USDT.P", True),
    ("BINANCE:BTCUSDT.P", "BINANCE:BTCUSDC", True),          # another dollar coin
    ("BINANCE:SOLUSDT.P", "BINANCE:SOLVUSDT.P", False),
    ("BINANCE:1INCHUSDT", "BINANCE:INCHUSDT", False),
    ("BINANCE:ETHUSDT", "BINANCE:ETHBTC", False),            # a ratio, not the coin
    ("DEX:solana:AbC", "DEX:solana:aBc", False),             # addresses are case-sensitive
    ("IDX:BBRI", "IDX:BBCA", False),
    ("NASDAQ:AAPL", "NASDAQ:AAPL", True),
])
def test_the_same_coin_is_known_under_any_symbol(a, b, same):
    assert (hunt.asset(a) == hunt.asset(b)) is same


@pytest.mark.parametrize("side", ["long", "short"])
def test_no_order_is_ever_stacked_on_a_coin_either_way(world, side):
    """Any paper order, by hand or from the Screener: one position or order a coin, whatever its exchange or side."""
    assert broker.place("BINANCE:SOLUSDT.P", "long", "market", 95.0, 110.0, path=bot.LEDGER)["ok"]
    stop, target = (95.0, 110.0) if side == "long" else (105.0, 90.0)
    for symbol in ("BINANCE:SOLUSDT.P", "BYBIT:SOLUSDT.P", "BINANCE:SOLUSDT"):
        out = broker.place(symbol, side, "market", stop, target, path=bot.LEDGER)
        assert [c["id"] for c in out["checks"] if not c["pass"]] == ["duplicate"], symbol
    by_setup = broker.place_setups([{"symbol": "BYBIT:SOLUSDT.P", "side": side, "setup": {
        "spec": "s", "plan": {"entry": 100.0, "stop": stop, "targets": [target]}}}], path=bot.LEDGER)[0]
    assert [c["id"] for c in by_setup["refused"]] == ["duplicate"]
    assert len(orders()) == 1 and broker.place("BINANCE:ADAUSDT.P", side, "market", stop, target, path=bot.LEDGER)["ok"]


def test_the_bot_never_offers_a_coin_that_is_held_under_another_symbol(world):
    assert broker.place("BYBIT:1000PEPEUSDT.P", "short", "market", 105.0, 90.0, path=bot.LEDGER)["ok"]
    world.rows = [row("PEPE"), row("PEPE", "short", bar=2), row("ADA")]
    play()
    bot.tick(10_000.0, world.ask)
    assert bot.status()["runs"][0]["candidates"] == 1 and "PEPE" not in world.asked[0]


def test_a_strategy_that_failed_is_never_offered_and_the_agent_is_not_paid_to_look(world):
    """Retired (watch only), or failed on coins of this size: all 17 of the first trades came from a retired one."""
    bad = [row("SOL") | {"watch_only": True}, row("ADA") | {"size_test": {"rank": 150, "result": "failed"}},
           row("LTC") | {"size_test": {"rank": 26, "result": "unavailable"}}]
    ok = [row("DOT") | {"size_test": {"rank": 9, "result": "supported"}},
          row("XRP") | {"size_test": {"rank": None, "result": "unknown"}}, row("BTC") | {"size_test": None}]
    fired, cands = bot.candidates([job(bad + ok)], set(), set(), CFG)
    assert fired == 6 and {c["row"]["symbol"] for c in cands} == {f"BINANCE:{c}USDT.P" for c in ("DOT", "XRP", "BTC")}
    world.rows = bad
    play()
    bot.tick(10_000.0, world.ask)
    run = bot.status()["runs"][0]
    assert world.asked == [] and run["candidates"] == 0 and not orders()
    assert "3 setups that fired were left out" in run["note"]


def test_the_bot_says_when_no_strategy_of_the_kind_is_live():
    none, some = job([]), job([], "swing")
    none["result"]["strategies"], some["result"]["strategies"] = [], [{"name": "S"}]
    note = bot.why_none([none, some])
    assert "No crypto intraday strategy is live." in note and "swing" not in note and "left out" not in note


def test_one_pick_a_coin_even_when_listed_on_two_exchanges():
    cands = bot.candidates([job([row("SOL", score=9), row("SOL", "short", venue="BYBIT", score=8)]),
                            job([row("SOL", bar=5, score=7)], "swing")], set(), set(), CFG)[1]
    picks = [{"id": i, "confidence": "high"} for i in (1, 2, 3)]
    assert len(cands) == 3 and len(bot.parse(json.dumps({"picks": picks}), cands, 3, CFG)[0]) == 1


def test_a_coin_opened_while_the_agent_thinks_is_not_stacked(world):
    world.rows = [row("SOL", score=99), row("ADA"), row("DOT")]
    world.reply = {"picks": [{"id": 1, "confidence": "high"}]}
    world.hook = lambda: broker.place("BYBIT:SOLUSDT.P", "short", "market", 105.0, 90.0, path=bot.LEDGER)
    play()
    bot.tick(10_000.0, world.ask)
    pick = bot.status()["runs"][0]["picks"][0]
    assert not pick["ok"] and "same coin" in pick["error"]
    assert [(o["symbol"], o["side"]) for o in orders()] == [("BYBIT:SOLUSDT.P", "short")]


# ── the loop ─────────────────────────────────────────────────
def test_it_starts_paused_and_does_nothing(world):
    bot.tick(10_000.0, world.ask)
    assert not bot.settings()["running"] and not world.started and not world.asked
    assert bot.status()["stage"] == "paused"


def test_a_check_scans_picks_sizes_and_places(world):
    world.status = "running"
    play()
    bot.tick(10_000.0, world.ask)
    bot.tick(10_015.0, world.ask)
    assert world.started == ["intraday"] and not world.asked and bot.status()["stage"] == "scanning"
    world.status = "done"
    bot.tick(10_030.0, world.ask)
    run = bot.status()["runs"][0]
    assert (run["found"], run["candidates"], len(run["picks"]), run["error"]) == (5, 5, 3, None)
    assert all(p["ok"] and p["risk_pct"] <= bot.cap() for p in run["picks"]) and len(world.asked) == 1
    placed = orders()
    assert len(placed) == 3 and all(o["setup"]["bot"]["run"] == run["id"] and o["type"] == "market" for o in placed)
    for o in placed:  # the size is the risk over the stop distance plus the 0.05% perp fees on 100 and 95 (D-190 audit)
        assert o["qty"] * (5 + 195 * 0.0005) == pytest.approx(100_000 * o["setup"]["bot"]["risk_pct"] / 100, rel=1e-3)
    st = bot.status()
    assert st["open"]["orders"] == 3 and st["stage"] == "waiting" and st["next_at"] == 10_000.0 + 3_600
    assert (st["ai"]["calls_per_day"], bot._read("state.json", {})["ai"]["calls"]) == (24, 1)


def test_setups_already_offered_are_not_offered_again(world):
    play()
    bot.tick(10_000.0, world.ask)
    bot.tick(10_000.0 + 3_599, world.ask)
    assert len(world.started) == 1
    bot.tick(10_000.0 + 3_600, world.ask)
    assert len(world.started) == 2 and len(world.asked) == 1 and len(orders()) == 3
    assert "not called" in bot.status()["runs"][0]["note"]


def test_no_check_starts_while_the_lid_is_closed(world):
    """2026-12-06: lid shut, macOS dark-wakes for seconds every 15-18 minutes and checks started there froze mid-scan."""
    play()
    world.lid = True
    bot.tick(10_000.0, world.ask)
    assert not world.started and "cycle" not in bot._read("state.json", {}) and bot.status()["stage"] == "waiting"
    world.lid = False  # opened: the check that was due starts at once
    bot.tick(10_015.0, world.ask)
    assert world.started == ["intraday"] and len(orders()) == 3


@pytest.mark.parametrize(("lid", "caps", "skip"), [
    ("Yes", 9, True),     # shut, dark wake: CPU and network only
    ("Yes", 15, False),   # shut but fully awake (D-217)
    ("Yes", None, True),  # shut and no capability line: treated as a dark wake
    ("No", 15, False), ("No", 9, False)])
def test_the_lid_only_stops_checks_when_the_mac_is_not_fully_awake(monkeypatch, lid, caps, skip):
    out = f'"AppleClamshellState" = {lid}\n' + (f'"System Capabilities" = {caps}\n' if caps else "")
    monkeypatch.setattr(bot.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": out})())
    assert bot.lid_closed() is skip


def test_a_delisting_notice_starts_a_check_before_the_next_one_is_due(world, monkeypatch):
    """Round 15 W3: waiting for the next check cost the delisting short -0.36R a trade on validation."""
    play()
    bot.tick(10_000.0, world.ask)
    seen = len(world.started)
    bot.tick(10_100.0, world.ask)
    assert len(world.started) == seen  # the next check is an hour away
    monkeypatch.setattr(bot, "notice_due", lambda last, now: last < 10_200.0 <= now)
    bot.tick(10_200.0, world.ask)
    assert len(world.started) == seen + 1


def test_notice_due_is_the_first_hourly_open_five_minutes_after_the_notice(monkeypatch):
    from lemma.data import binance_notices as bn
    monkeypatch.setattr(bn, "delistings", lambda: {"ABCUSDT": [10 * 3_600.0 + 3_400.0]})  # 10:56:40, entry 12:00
    assert not REAL_NOTICE_DUE(0.0, 11 * 3_600.0 + 1)  # 11:00: the signal bar is still open
    assert REAL_NOTICE_DUE(11 * 3_600.0 + 1, 12 * 3_600.0 + 15)
    assert not REAL_NOTICE_DUE(12 * 3_600.0 + 15, 12 * 3_600.0 + 30)  # once only
    monkeypatch.setattr(bn, "delistings", lambda: 1 / 0)
    assert not REAL_NOTICE_DUE(0.0, 1e10)  # an unreadable feed leaves the regular check


@pytest.mark.parametrize("reply", [RuntimeError("usage limit"), "I cannot help", '{"note": "no list"}'])
def test_a_bad_answer_places_nothing_and_the_setups_come_back(world, reply):
    good, world.reply = world.reply, reply
    play()
    bot.tick(10_000.0, world.ask)
    assert "nothing was placed" in bot.status()["runs"][0]["error"] and not orders()
    world.reply = good
    bot.tick(20_000.0, world.ask)
    assert len(orders()) == 3


def test_pausing_while_the_agent_thinks_places_nothing(world):
    world.hook = lambda: bot.save_settings(running=False)
    play()
    bot.tick(10_000.0, world.ask)
    assert not orders() and "Paused" in bot.status()["runs"][0]["error"]


def test_pausing_between_orders_stops_the_rest(world, monkeypatch):
    real = bot._order
    monkeypatch.setattr(bot, "_order", lambda *a: (real(*a), bot.save_settings(running=False))[0])
    play()
    bot.tick(10_000.0, world.ask)
    assert len(orders()) == 1
    assert [p["ok"] for p in bot.status()["runs"][0]["picks"]] == [True, False, False]


def test_pausing_during_the_scan_closes_the_check(world):
    world.status = "running"
    play()
    bot.tick(10_000.0, world.ask)
    bot.save_settings(running=False)
    world.status = "done"
    bot.tick(10_015.0, world.ask)
    assert not world.asked and "Paused" in bot.status()["runs"][0]["error"]


@pytest.mark.parametrize("stage", ["picking", "placing"])
def test_a_check_cut_off_by_a_restart_is_closed_not_repeated(world, stage):
    play()
    bot._write("state.json", {"last": 10_000.0, "cycle": {"id": "x", "stage": stage, "stage_note": "", "jobs": {}, "picks": []}})
    bot.tick(10_015.0, world.ask)
    bot.tick(10_030.0, world.ask)
    assert not world.asked and not orders() and "stopped" in bot.status()["runs"][0]["error"]


def test_a_failed_scan_is_reported(world):
    world.status = "error"
    play()
    bot.tick(10_000.0, world.ask)
    assert "boom" in bot.status()["runs"][0]["error"] and not world.asked


def test_every_check_runs_its_own_new_scan(world, monkeypatch):
    """Coins only come from a scan this check ran: never from one that had just finished."""
    seen = []
    monkeypatch.setattr(scan, "latest", lambda *a: job([row("OLD")], id_="b" * 12) | {"finished": 9_999.0})
    monkeypatch.setattr(scan, "get", lambda i: seen.append(i) or job(world.rows))
    bot.save_settings(every_min=30, kinds=["intraday", "swing"])
    play()
    for n in (1, 2, 3):
        bot.tick(10_000.0 + (n - 1) * 1_800, world.ask)
        assert world.started == ["intraday", "swing"] * n
    assert set(seen) == {"a" * 12} and "OLD" not in world.asked[0]


@pytest.mark.parametrize("running", ["queued", "running"])
def test_it_never_joins_a_scan_that_was_already_running(world, monkeypatch, running):
    earlier = job([row("OLD")], id_="b" * 12) | {"status": running}
    monkeypatch.setattr(scan, "latest", lambda *a: earlier)
    play()
    bot.tick(10_000.0, world.ask)
    assert not world.started and "then running a new one" in bot.status()["stage_note"]
    earlier["status"], world.busy = "done", True  # that one has finished, but the other kind's scan is running
    bot.tick(10_015.0, world.ask)
    assert not world.started
    world.busy = False
    bot.tick(10_030.0, world.ask)
    assert world.started == ["intraday"] and len(orders()) == 3


def test_a_failed_scan_never_falls_back_to_an_older_one(world, monkeypatch):
    monkeypatch.setattr(scan, "latest", lambda *a: job(world.rows, id_="b" * 12))
    world.status = "error"
    play()
    bot.tick(10_000.0, world.ask)
    assert world.started == ["intraday"] and not world.asked and not orders()
    assert "scan failed" in bot.status()["runs"][0]["error"]


@pytest.mark.parametrize(("price", "ok"), [(101.2, True), (101.3, False), (98.8, True), (98.7, False)])
def test_an_entry_is_refused_once_the_price_is_a_quarter_r_away_either_way(world, price, ok):
    """1.3 above is 0.26R past a long's entry, and 0.26R back towards a short's stop: the backtest has neither trade."""
    world.price = price
    play()
    bot.tick(10_000.0, world.ask)
    picks = bot.status()["runs"][0]["picks"]
    assert {p["side"] for p in picks} == {"long", "short"} and all(p["ok"] is ok for p in picks)
    if not ok:
        past = "long" if price > 100 else "short"
        assert all(("past the entry" if p["side"] == past else "back towards the stop") in p["error"] for p in picks)


# ── limit plans (Rassam, 2026-12-01: "allow it to run limit positions") ──────────────────────────────────────────
def check(world, now):
    """Run one whole check at `now`; returns its record."""
    for _ in range(3):
        bot.tick(now, world.ask)
    return bot.status()["runs"][0]


def test_a_limit_plan_is_placed_as_a_limit_order_at_the_smallest_size_and_kept_apart(world):
    world.rows, world.coins = [], [coin("SOL")]
    world.reply = {"note": "ok", "picks": [{"id": 1, "confidence": "high", "why": "w", "against": "a"}]}
    play()
    run = check(world, 10_000.0)
    assert run["picks"][0]["ok"], run["picks"][0]["error"]
    o = orders()[0]
    assert (o["type"], o["price"], o["stop"], o["target"], o["expires"]) == ("limit", 98.0, 96.0, 102.0, 4e9)
    assert o["setup"]["order"] == "limit" and o["setup"]["spec"] == "limit:intraday" and o["setup"]["bot"]["run"] == run["id"]
    # 0.3% of 100,000 lost at the stop, the 0.05% perp fees on entry and stop included (D-190 audit)
    assert o["qty"] * (o["price"] - o["stop"] + (o["price"] + o["stop"]) * 0.0005) == pytest.approx(300)
    shown = run["picks"][0]
    assert shown["order"] == "limit" and shown["size"] == "low" and shown["risk_pct"] == 0.3 and shown["price"] == 98.0


def test_the_bot_cancels_its_limit_order_when_the_plan_drops_out_of_the_scan(world, monkeypatch):
    """Rassam, 2026-12-04: "cancel when the setup drops out of the scan". Only the bot's own orders, only when the new
    scan planned the coin again without that side; a coin the scan could not plan says nothing."""
    monkeypatch.setattr(bot, "config", lambda: CFG | {"pick_share": 1.0})
    world.rows, world.coins = [], [coin(c) for c in ("SOL", "ADA", "XRP")]
    play()
    first = check(world, 10_000.0)
    assert [p["symbol"][8:11] for p in first["picks"] if p["ok"]] == ["SOL", "ADA", "XRP"]
    broker.place("BINANCE:DOTUSDT.P", "long", "limit", 96.0, 102.0, price=98.0, now=10_500.0, path=bot.LEDGER)  # Rassam's own
    world.coins = [coin("SOL", long=None), coin("ADA"), coin("DOT", long=None)]  # XRP: its candles could not be read
    second = check(world, 10_000.0 + 3_600)
    assert sorted(o["symbol"][8:11] for o in orders()) == ["ADA", "DOT", "XRP"]
    assert second["cancelled"] == [{"symbol": "BINANCE:SOLUSDT.P", "side": "long", "kind": "intraday", "price": 98.0,
                                    "ok": True, "error": None}]
    gone = broker.load(bot.LEDGER)["unfilled"]
    assert [(u["symbol"], u["reason"]) for u in gone] == [("BINANCE:SOLUSDT.P", "dropped")]


def test_a_dropped_plan_counts_as_unfilled_but_a_cancel_by_hand_does_not():
    from lemma.forwardtest import brief
    got = brief.fills(1, [{"reason": r} for r in ("dropped", "expired", "cancelled")], 2.0, 1)
    assert (got["dropped"], got["cancelled"], got["fill_pct"], got["per_order_r"]) == (1, 1, 100 / 3, 2.0 / 3)


def test_a_limit_pick_stays_at_the_smallest_size_whatever_the_evidence_and_confidence():
    cands = bot.limit_offers([job([], coins=[coin("SOL")])], set(), set(), CFG)
    strong = [c | {"points": [{"label": str(i), "ok": True} for i in range(7)]} for c in cands]
    text = json.dumps({"picks": [{"id": 1, "confidence": "high"}]})
    assert bot.parse(text, strong, 1, CFG)[0][0]["size"] == "low"


def test_only_the_best_plans_of_a_candle_are_offered_and_the_list_never_slides_down():
    coins = [coin(f"C{i}", long=float(i)) for i in range(10)]
    first = bot.limit_offers([job([], coins=coins)], set(), set(), CFG)
    assert [c["row"]["symbol"] for c in first] == ["BINANCE:C9USDT.P", "BINANCE:C8USDT.P", "BINANCE:C7USDT.P"]
    judged, held = {c["key"] for c in first}, {"C9", "C8"}
    assert bot.limit_offers([job([], coins=coins)], judged, held, CFG) == []  # the same candle: nothing further down
    newer = [c | {"bar_time": 2} for c in coins]
    assert [c["row"]["symbol"][8:10] for c in bot.limit_offers([job([], coins=newer)], judged, held, CFG)] == ["C7", "C6", "C5"]


def test_each_kind_has_its_own_list():
    jobs = [job([], kind, coins=[coin(f"{kind[0].upper()}{i}") for i in range(5)]) for kind in ("intraday", "swing")]
    got = bot.limit_offers(jobs, set(), set(), CFG)
    assert [c["kind"] for c in got] == ["intraday"] * 3 + ["swing"] * 3
    assert {c["row"]["spec"] for c in got} == {"limit:intraday", "limit:swing"}


def test_a_coin_is_offered_once_on_its_better_side_and_old_candles_or_held_coins_are_not():
    coins = [coin("BOTH", long=40.0, short=60.0), coin("NONE", long=None), coin("OLD", long=99.0, bar=0), coin("HELD", long=99.0)]
    got = bot.limit_offers([job([], coins=coins)], set(), {"HELD"}, CFG)
    assert [(c["row"]["symbol"], c["row"]["side"]) for c in got] == [("BINANCE:BOTHUSDT.P", "short")]


def test_equal_scores_put_the_more_traded_coin_first():
    got = bot.limit_offers([job([], coins=[coin("THIN", value=1e5), coin("DEEP", value=9e7)])], set(), set(), CFG)
    assert [c["row"]["symbol"] for c in got] == ["BINANCE:DEEPUSDT.P", "BINANCE:THINUSDT.P"]


def test_limit_plans_can_be_turned_off_in_the_config():
    assert bot.limit_offers([job([], coins=[coin("SOL")])], set(), set(), CFG | {"limit_offer": 0}) == []


def test_no_swing_limit_longs_while_btc_is_in_a_fast_bear(monkeypatch):
    # round 14.5 B (D-190): BTC >15% below its close 30 days ago -> swing longs off, shorts and intraday untouched
    coins = [coin("SOL", long=90.0, short=40.0), coin("ADA", long=60.0)]
    jobs = [job([], coins=coins, kind=k) for k in ("intraday", "swing")]
    cfg = CFG | {"limit_offer": {"intraday": 5, "swing": 5}}
    monkeypatch.setattr(bot, "fast_bear", lambda: True)
    got = [(c["kind"], c["row"]["symbol"][8:11], c["row"]["side"]) for c in bot.limit_offers(jobs, set(), set(), cfg)]
    assert got == [("intraday", "SOL", "long"), ("intraday", "ADA", "long"), ("swing", "SOL", "short")]
    monkeypatch.setattr(bot, "fast_bear", lambda: False)
    assert [c["row"]["side"] for c in bot.limit_offers(jobs[1:], set(), set(), cfg)] == ["long", "long"]


def test_limit_offer_can_be_set_for_each_kind():
    # Rassam, 2026-12-07: "stop the intraday limit plans" (D-175)
    jobs = [job([], coins=[coin("SOL")], kind=k) for k in ("intraday", "swing")]
    got = bot.limit_offers(jobs, set(), set(), CFG | {"limit_offer": {"intraday": 0, "swing": 3}})
    assert [c["kind"] for c in got] == ["swing"]
    assert bot.limit_offer({"limit_offer": {"swing": 3}}, "intraday") == 0  # a kind left out gets none
    # Rassam, 2026-12-22: "turn off swing limit plans" (D-209)
    assert bot.limit_offer(bot.config(), "intraday") == bot.limit_offer(bot.config(), "swing") == 0


def test_the_agent_is_told_a_candidate_is_an_untested_limit_plan(world):
    world.rows, world.coins = [row("ADA")], [coin("SOL", pump=True)]
    play()
    check(world, 10_000.0)
    market, limit = [ln for ln in world.asked[0].splitlines() if ln[:2] in ("1.", "2.")]
    assert "LIMIT" not in market
    assert "SOLUSDT long" in limit and "LIMIT PLAN, untested, no strategy" in limit and "waits at 98 (support, 2.0% away)" in limit
    assert "24h volume $5.0M" in limit and "PUMP WARNING" in limit


def test_a_strategy_setup_on_the_same_coin_comes_before_its_limit_plan(world):
    world.rows, world.coins = [row("SOL")], [coin("SOL"), coin("ADA")]
    world.reply = {"note": "ok", "picks": [{"id": i, "confidence": "low"} for i in (1, 2)]}
    play()
    run = check(world, 10_000.0)
    assert run["candidates"] == 2  # SOL's setup and ADA's plan
    assert [(p["symbol"], p["order"]) for p in run["picks"]] == [("BINANCE:SOLUSDT.P", "market")]  # at most 60% are taken


def test_every_check_keeps_what_each_scan_did_and_why_its_setups_were_left_out(world):
    world.rows = [row("OK"), row("LOWRR", rr=1.5), row("SIZE") | {"size_test": {"result": "failed"}},
                  row("UNK") | {"size_test": {"result": "unavailable"}}, row("BAD") | {"watch_only": True}, row("IDLE", fired=False)]
    world.coins = [coin("PLAN"), coin("PAIR", short=1.0)]
    play()
    run = check(world, 10_000.0)
    assert run["scans"] == [{"kind": "intraday", "scanned": 559, "universe": 559, "strategies": 1, "fired": 5, "offered": 1,
                             "dropped": {"below 2R": 1, "its strategy failed on coins of this size": 1,
                                         "the coin's size could not be read": 1, "its strategy failed testing": 1},
                             "near_misses": 0, "plans": 3, "plans_offered": 2}]  # IDLE: crypto takes no near-miss


def test_setups_offered_before_and_held_coins_are_counted_as_such():
    rows = [row("SEEN"), row("HELD")]
    report = bot.scan_report([job(rows)], {bot.key_of(rows[0])}, {"HELD"}, CFG, [], [])
    assert report[0]["dropped"] == {"already offered on this candle": 1, "the coin already has a trade or order": 1}


def test_a_failed_scan_is_shown_beside_the_one_that_worked(world, monkeypatch):
    bot.save_settings(running=False, kinds=["intraday", "swing"])
    monkeypatch.setattr(scan, "start", lambda m, kind, v: ("a" if kind == "intraday" else "b") * 12)
    monkeypatch.setattr(scan, "get", lambda i: job([], "intraday") if i[0] == "a" else
                        job([], "swing") | {"status": "error", "error": "boom", "result": None})
    play()
    run = check(world, 10_000.0)
    assert [(s["kind"], s.get("error")) for s in run["scans"]] == [("intraday", None), ("swing", "Swing scan failed: boom")]


def test_an_unexpected_error_closes_the_check(world, monkeypatch):
    monkeypatch.setattr(bot, "candidates", lambda *a: 1 / 0)
    play()
    for t in (10_000.0, 10_015.0):
        bot.tick(t, world.ask)
    assert len(bot.status()["runs"]) == 1 and "ZeroDivisionError" in bot.status()["runs"][0]["error"]


def test_only_one_process_runs_the_bot(world):
    play()
    bot.DIR.mkdir(parents=True, exist_ok=True)
    with (bot.DIR / ".lock").open("w") as other:
        fcntl.flock(other, fcntl.LOCK_EX)
        bot.tick(10_000.0, world.ask)
    assert not world.started


def test_settings_are_checked_and_only_play_restarts_the_clock(world):
    for bad in ({"every_min": 5}, {"kinds": []}, {"kinds": ["scalp"]}):
        with pytest.raises(ValueError):
            bot.save_settings(**bad)
    play(50.0)
    play(99.0)
    assert bot.settings()["played"] == 50.0  # already playing
    s = bot.save_settings(every_min=30)
    assert bot.due_at(s, {"last": 100.0}) == 100.0 + 1_800 and bot.due_at(s, {"last": 10.0}) == 50.0


def test_the_picker_file_names_a_model_and_a_prompt():
    model, prompt = bot.picker()
    assert model == "sonnet" and '"picks"' in prompt and "never all" in prompt


def test_the_api_checks_changes_and_refuses_other_sites(world):
    from fastapi.testclient import TestClient

    from lemma.api.app import app

    c = TestClient(app)
    assert c.put("/api/forward-bot", json={"every_min": 30}).json()["ai"]["calls_per_day"] == 48
    for bad in ({"every_min": 45}, {"kinds": []}, {"kinds": ["scalp"]}):
        assert c.put("/api/forward-bot", json=bad).status_code == 422
    assert c.put("/api/forward-bot", json={"running": True}, headers={"origin": "https://evil.example"}).status_code == 403
    assert not bot.settings()["running"]
    assert c.put("/api/forward-bot", json={"running": True}).json()["running"]
    assert c.put("/api/forward-bot", json={"running": False}).json()["stage"] == "paused"


# ── the IDX bot (D-163) ──────────────────────────────────────
MON_10 = datetime(2026, 12, 7, 10, 0, tzinfo=bot.JKT).timestamp()  # a Monday, 10:00 in Jakarta


def idx_row(stock="BBRI", rr=1.0, bar=1):
    """An IDX long at 1,000 (ticks of 5): stop 950, target at `rr`."""
    return row() | {"symbol": f"IDX:{stock}", "rr": rr, "bar_time": bar, "tf": "1h",
                    "plan": {"entry": 1000.0, "stop": 950.0, "targets": [1000.0 + 50 * rr], "atr_pct": 2.0, "value_traded": 25e9}}


@pytest.fixture
def idx(world, monkeypatch):
    world.markets, world.systems, world.price = [], [], 1000.0
    world.rows = [idx_row(s) for s in ("BBRI", "TLKM", "ASII", "BMRI")]  # 4 x pick_share 0.6: at most 2 picks
    world.reply = {"note": "ok", "picks": [{"id": i, "confidence": "low", "why": "w", "against": "a"} for i in (1, 2)]}
    monkeypatch.setattr(bot, "config", lambda: CFG | {"idx": {"min_rr": 0}})
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0, "idx": 100_000_000.0})
    monkeypatch.setattr(scan, "start", lambda m, kind, v: world.markets.append(m) or world.started.append(kind) or "a" * 12)
    ask = world.ask
    world.ask = lambda prompt, system, *, model: world.systems.append(system) or ask(prompt, system, model=model)
    bot.save_settings(running=False, kinds=["intraday"], market="idx")
    return world


def test_idx_open_hours_are_weekdays_nine_to_five_jakarta():
    at = lambda *a: datetime(*a, tzinfo=bot.JKT).timestamp()
    assert bot.idx_open_at(MON_10) == MON_10
    assert bot.idx_open_at(at(2026, 12, 7, 8, 0)) == at(2026, 12, 7, 9, 0)      # before the open: that morning
    assert bot.idx_open_at(at(2026, 12, 7, 17, 0)) == at(2026, 12, 8, 9, 0)     # after 17:00: the next day
    assert bot.idx_open_at(at(2026, 12, 11, 18, 0)) == at(2026, 12, 14, 9, 0)   # Friday night: Monday
    assert bot.idx_open_at(at(2026, 12, 12, 11, 0)) == at(2026, 12, 14, 9, 0)   # Saturday: Monday


def test_the_idx_bot_scans_idx_takes_any_rr_and_trades_in_the_idx_account(idx):
    bot.save_settings(running=True, now=MON_10, market="idx")
    bot.tick(MON_10, idx.ask, market="idx")
    assert idx.markets == ["idx"] and len(idx.asked) == 1 and "Forward picker, IDX" in idx.systems[0]
    assert "Open IDX paper trades" in idx.asked[0] and "traded Rp 25.0bn a day" in idx.asked[0]
    run = bot.status("idx")["runs"][0]
    assert (run["found"], run["candidates"], run["error"], run["market"]) == (4, 4, None, None)  # 1R setups: no minimum
    placed = orders()
    assert [o["market"] for o in placed] == ["idx", "idx"] and all(o["lots"] and o["qty"] % 100 == 0 for o in placed)
    assert all(o["setup"]["bot"]["run"] == run["id"] for o in placed)
    # the crypto bot is untouched: its own settings, no run, and none of these orders counted as its trades
    assert not bot.settings()["running"] and not bot.status()["runs"] and bot.status()["open"]["orders"] == 0
    assert bot.status("idx")["open"]["orders"] == 2 and bot._dir("idx") != bot._dir("crypto")


def test_the_crypto_bot_keeps_its_two_r_minimum(idx):
    """The IDX block applies to IDX only: the same 1R setup is dropped by the crypto rules."""
    assert bot.why_not(idx_row(), set(), set(), bot.config_for("crypto")) == "below 2R"
    assert bot.why_not(idx_row(), set(), set(), bot.config_for("idx")) is None


def test_the_idx_bot_waits_for_the_market_to_open(idx):
    sat = datetime(2026, 12, 12, 11, 0, tzinfo=bot.JKT).timestamp()
    bot.save_settings(running=True, now=sat, market="idx")
    bot.tick(sat, idx.ask, market="idx")
    st = bot.status("idx")
    assert not idx.started and st["stage"] == "waiting"
    assert st["next_at"] == datetime(2026, 12, 14, 9, 0, tzinfo=bot.JKT).timestamp()
    assert st["ai"]["calls_per_day"] == 8  # 09:00 to 17:00, hourly


def test_the_real_config_has_no_idx_rr_minimum():
    cfg = bot.yaml.safe_load((bot.ROOT / "config" / "screener.yaml").read_text())["forward_bot"]
    # 2026-12-13: the IDX bot takes every setup; near-miss buying is off since 2026-12-22 (D-206); crypto does neither
    assert cfg["idx"] == {"min_rr": 0, "take_all": True, "near_miss": False} and cfg["min_rr"] >= 2  # off: D-206
    assert not cfg.get("take_all") and not cfg.get("near_miss")
    assert bot.picker("idx")[0] == bot.picker("crypto")[0] == "sonnet"


ALL_IDX = {"idx": {"min_rr": 0, "take_all": True, "near_miss": True}}


def test_the_idx_bot_takes_every_setup_and_the_agent_only_rates_them(idx, monkeypatch):
    """Rassam, 2026-12-13: all picks. One the agent leaves out is still taken, at the low size."""
    monkeypatch.setattr(bot, "config", lambda: CFG | ALL_IDX)
    idx.reply = {"note": "ok", "picks": [{"id": 1, "confidence": "high", "why": "w", "against": "a"}]}
    bot.save_settings(running=True, now=MON_10, market="idx")
    bot.tick(MON_10, idx.ask, market="idx")
    assert idx.asked[0].startswith("Rate every one of these 4: all of them are taken")
    picks = bot.status("idx")["runs"][0]["picks"]
    assert len(picks) == len(orders()) == 4 and all(p["ok"] for p in picks)
    assert sorted(p["confidence"] for p in picks) == ["high", "low", "low", "low"]
    assert sum(p["why"].startswith("Not rated by the agent") for p in picks) == 3
    assert bot.max_picks(37, bot.config_for("idx")) == 37 and bot.max_picks(37, bot.config_for("crypto")) == 20


def test_near_misses_are_offered_one_a_stock_and_never_beside_a_setup_that_fired():
    cfg = {**CFG, **ALL_IDX["idx"]}
    spec = lambda r, s: r | {"spec": f"strategies/{s}.yaml"}
    rows = [spec(idx_row("BBRI"), "a"), spec(idx_row("BBRI") | {"fired": False}, "b"),   # BBRI fired: no near-miss
            spec(idx_row("TLKM") | {"fired": False}, "a"), spec(idx_row("TLKM") | {"fired": False}, "b"),
            spec(idx_row("ASII") | {"fired": False}, "a")]
    found, cands = bot.candidates([job(rows)], set(), set(), cfg)
    got = sorted((bot.asset(c["row"]["symbol"]), c["row"]["spec"], c["order"]) for c in cands)
    assert found == 1 and got == [("IDX:ASII", "strategies/a.yaml", "near_miss"), ("IDX:BBRI", "strategies/a.yaml", "market"),
                                  ("IDX:TLKM", "strategies/a.yaml", "near_miss")]  # each stock's first row in scan order
    assert [c["order"] for c in bot.candidates([job(rows)], set(), set(), {**CFG, "min_rr": 0})[1]] == ["market"]
    _, held = bot.candidates([job(rows)], set(), {bot.asset("IDX:TLKM")}, cfg)
    assert bot.asset("IDX:TLKM") not in {bot.asset(c["row"]["symbol"]) for c in held}


def test_a_near_miss_is_bought_at_market_at_the_low_size_and_judged_apart(idx, monkeypatch):
    """Even when its strategy enters on a buy stop: Rassam chose market entries for the Brief's picks."""
    from lemma.forwardtest import brief
    monkeypatch.setattr(bot, "config", lambda: CFG | ALL_IDX)
    monkeypatch.setattr(bot, "route", lambda spec, root=bot.ROOT: "2026-12-13")  # a paper-route strategy: not FLAT
    r = idx_row("BBRI") | {"fired": False, "met": 4, "total": 5}
    r["plan"] = r["plan"] | {"entry_stop": {"within_bars": 2, "bar_time": 1}}
    idx.rows = [r]
    idx.reply = {"note": "ok", "picks": [{"id": 1, "confidence": "high", "why": "w", "against": "a"}]}
    bot.save_settings(running=True, now=MON_10, market="idx")
    bot.tick(MON_10, idx.ask, market="idx")
    assert "NEAR-MISS, untested: its entry has not fired (4 of 5 conditions hold)" in idx.asked[0]
    assert "buy stop at" not in idx.asked[0]
    (o,) = orders()
    assert o["type"] == "market" and o["setup"]["near_miss"] and o["setup"]["plan"]["entry_stop"] is None
    assert (o["setup"]["bot"]["size"], o["setup"]["bot"]["risk_pct"]) == ("low", CFG["risk_pct"]["low"])
    assert bot.status("idx")["runs"][0]["picks"][0]["order"] == "near_miss"
    assert brief._order(o) == "near_miss" and brief._order({"setup": {"fired": False}}) == "market"
    assert "near-miss the IDX bot bought at market" in brief.why(o["setup"] | {"how": "recorded", "grade": "B"})


def test_the_agent_sees_how_thin_a_stock_is():
    """Most IDX stocks trade under Rp 1bn a day; a median of 0 is known, not unknown."""
    assert [bot._traded(v, "idx") for v in (25e9, 2e8, 0.0, None)] == [
        "traded Rp 25.0bn a day", "traded Rp 200m a day", "traded Rp 0m a day", "volume unknown"]
    assert bot._traded(5e6, "crypto") == "24h volume $5.0M"


def test_a_near_miss_never_counts_for_its_strategys_paper_route():
    spec, since = "strategies/x.yaml", "2026-12-13"
    t = datetime(2026, 12, 14).timestamp()
    trades = [{"setup": {"spec": spec}, "opened": t, "r": 2.0},
              {"setup": {"spec": spec, "near_miss": True}, "opened": t, "r": -1.0}]
    rec = bot.route_record(spec, since, {"trades": trades})
    assert (rec["trades"], rec["total_r"]) == (1, 2.0)


def test_the_api_runs_each_markets_bot_apart(idx):
    from fastapi.testclient import TestClient

    from lemma.api.app import app

    c = TestClient(app)
    out = c.put("/api/forward-bot?market=idx", json={"running": True, "kinds": ["intraday", "swing"]}).json()
    assert out["market"] == "idx" and out["running"] and out["kinds"] == ["intraday", "swing"]
    assert not c.get("/api/forward-bot").json()["running"]  # crypto is still paused
    assert c.get("/api/forward-bot?market=us").status_code == 422


# ── the ledger ───────────────────────────────────────────────
def test_the_ledger_waits_for_another_process(monkeypatch, tmp_path):
    monkeypatch.setattr(broker, "STORE", tmp_path / "paper.json")
    got = threading.Event()

    def writer():
        with broker._locked(broker.STORE):
            got.set()

    with (tmp_path / ".paper.lock").open("w") as other:
        fcntl.flock(other, fcntl.LOCK_EX)
        t = threading.Thread(target=writer, daemon=True)
        t.start()
        assert not got.wait(0.2)
    assert got.wait(2)
    t.join(2)


def test_the_agent_is_told_when_a_setup_enters_on_a_buy_stop():
    r = row("BBRI")
    r["plan"] |= {"entry": 4010.0, "entry_stop": {"within_bars": 2, "bar_time": 1}}
    ask = lambda r: bot.question([{"row": r, "points": bot.confluence(r), "order": "market", "kind": "swing"}],
                                 {"positions": [], "orders": []}, 1, "idx")
    assert "buy stop at 4010, live 2 sessions" in ask(r)
    assert "buy stop" not in ask(row("BBRI"))


# ── D-177's two recommended calls ────────────────────────────
LISTING = "strategies/crypto-listing-decay-short.yaml"


def test_the_delisting_short_is_capped_at_a_quarter_percent_until_its_forward_test_passes():
    assert bot.risk_for("high", CFG, "strategies/crypto-delisting-notice-short.yaml") == 0.25
    assert bot.risk_for("low", CFG, "strategies/crypto-delisting-notice-short.yaml") == 0.25
    assert bot.risk_for("high", CFG, "strategies/none.yaml") == min(1.0, bot.cap())


def test_every_listing_decay_signal_is_taken_at_a_flat_1pct_without_asking_the_agent(world):
    world.rows = [row("SOL", "short") | {"spec": LISTING}]
    play()
    bot.tick(10_000.0, world.ask)
    run = bot.status()["runs"][0]
    assert not world.asked and run["candidates"] == 0
    assert [(p["confidence"], p["size"], p["risk_pct"], p["ok"]) for p in run["picks"]] == [("flat", "flat", min(1.0, bot.cap()), True)]
    (o,) = orders()
    assert o["setup"]["bot"]["risk_pct"] == min(1.0, bot.cap()) and o["setup"]["spec"] == LISTING
    bot.tick(10_000.0 + 3_600, world.ask)  # the same signal is not taken twice
    assert len(orders()) == 1 and not world.asked


def test_the_agent_still_picks_the_rest_beside_a_flat_signal(world):
    world.rows = [row("SOL", "short") | {"spec": LISTING}, row("ADA")]
    play()
    bot.tick(10_000.0, world.ask)
    run = bot.status()["runs"][0]
    assert len(world.asked) == 1 and run["candidates"] == 1 and "SOL" not in world.asked[0]
    assert sorted(p["size"] for p in run["picks"]) == ["flat", "high"] and len(orders()) == 2


# ── D-188: the paper route ───────────────────────────────────
ROUTE = "strategies/r14-test-route.yaml"


def test_route_reads_its_since_date_and_nothing_else(tmp_path):
    (tmp_path / "strategies").mkdir()
    (tmp_path / ROUTE).write_text("name: x\npaper_route: {since: 2026-12-12}\n")
    (tmp_path / "strategies/plain.yaml").write_text("name: y\n")
    assert bot.route(ROUTE, tmp_path) == "2026-12-12"
    assert bot.route("strategies/plain.yaml", tmp_path) is None
    assert bot.route("strategies/missing.yaml", tmp_path) is None and bot.route(None, tmp_path) is None


def _trades(rs, spec=ROUTE, opened=1_800_000_000.0):
    return {"trades": [{"setup": {"spec": spec}, "opened": opened, "r": r} for r in rs]}


def test_route_record_applies_risk_yamls_kill_and_promote_rule():
    since = "2026-12-12"  # 1,765,497,600 UTC; every trade below opens after it unless said
    assert bot.route_record(ROUTE, since, _trades([-1.0] * 4))["state"] == "running"
    assert bot.route_record(ROUTE, since, _trades([-1.0] * 5))["state"] == "killed"         # -5R total
    assert bot.route_record(ROUTE, since, _trades([0.3, -0.31] * 15))["state"] == "killed"  # 30 trades, mean < 0
    assert bot.route_record(ROUTE, since, _trades([0.1] * 30))["state"] == "running"        # positive, under +0.15R
    rec = bot.route_record(ROUTE, since, _trades([0.2] * 30))
    assert (rec["state"], rec["trades"], rec["risk_pct"]) == ("promote", 30, 0.25)
    old = _trades([-1.0] * 9, opened=1_700_000_000.0)["trades"] + _trades([-1.0] * 9, spec="strategies/other.yaml")["trades"]
    assert bot.route_record(ROUTE, since, {"trades": old})["trades"] == 0  # before `since`, or another strategy


def test_a_paper_route_signal_is_taken_flat_until_its_kill_rule_fires(world, monkeypatch):
    monkeypatch.setattr(bot, "route", lambda spec, root=None: "2026-12-12" if spec == ROUTE else None)
    world.rows = [row("SOL", "short") | {"spec": ROUTE}]
    play()
    bot.tick(10_000.0, world.ask)
    (p,) = bot.status()["runs"][0]["picks"]
    assert not world.asked and (p["size"], p["risk_pct"], p["ok"]) == ("flat", min(0.25, bot.cap()), True)
    led = broker.load(bot.LEDGER)
    broker.save(led | _trades([-1.0] * 5), bot.LEDGER)
    world.rows = [row("ADA", "short") | {"spec": ROUTE}]
    bot.tick(10_000.0 + 3_600, world.ask)
    (p,) = bot.status()["runs"][0]["picks"]
    assert not p["ok"] and "paper route is stopped" in p["error"] and len(orders()) == 1


def test_a_paper_route_typo_stops_the_strategy_from_loading(tmp_path):
    from lemma.strategies.spec import check_route, load_spec

    assert check_route(None) == [] and check_route({"since": "2026-12-12"}) == []
    assert check_route({"since": "soon"}) and check_route({"since": "2026-12-12", "risk_pct": 1}) and check_route("x")
    f = tmp_path / "s.yaml"
    f.write_text("name: s\nmarket: crypto\nsymbols: [BINANCE:BTCUSDT]\ntimeframe: 1d\nlong: {rules: ['close > 0']}\n"
                 "paper_route: {since: 2026-12-12, risk_pct: 1.0}\n")
    with pytest.raises(ValueError, match="paper_route"):
        load_spec(f)


def test_the_bot_trades_only_proven_strategies(tmp_path):
    # Rassam, 2026-12-22: "fix the forward testing bots" (D-211)
    (tmp_path / "strategies").mkdir()
    for name, text in {"ok": "status: forward-testing", "live": "status: live", "new": "status: backtesting",
                       "route": "status: backtesting\npaper_route: {since: 2026-12-01}"}.items():
        (tmp_path / "strategies" / f"{name}.yaml").write_text(text, encoding="utf-8")
    got = {n: bot.proven(f"strategies/{n}.yaml", tmp_path) for n in ("ok", "live", "new", "route", "gone")}
    assert got == {"ok": True, "live": True, "new": False, "route": True, "gone": False}
    assert all(bot.proven(s) for s in bot.FLAT) and not bot.proven(None) and not bot.proven("limit:swing")
    assert bot.config()["proven_only"] and bot.config_for("idx")["proven_only"]
    row = {"symbol": "IDX:BBRI", "spec": "strategies/idx-intraday-vwap-reclaim-v3.yaml", "rr": 3, "fired": True, "strategy": "x",
           "side": "long", "bar_time": 1}
    assert bot.why_not(row, set(), set(), CFG | {"proven_only": True}) == "its strategy has not passed its tests"
    assert bot.why_not(row | {"spec": "strategies/idx-52w-high-hold-v10.yaml"}, set(), set(), CFG | {"proven_only": True}) is None


def test_a_booted_app_in_a_test_run_starts_no_background_job():
    """2026-12-22: the suite's own app boot ran the live loop on the real paper files."""
    from fastapi.testclient import TestClient

    from lemma.api import app as api

    before = {t.name for t in threading.enumerate()}
    with TestClient(api.app):
        new = {t.name for t in threading.enumerate()} - before
    assert not bot._started and not new & {"forward-bot", "forward-brief", "setup-watch", "brief-daily", "crypto-brief"}, new


def test_one_broken_account_file_is_one_row_with_an_error(monkeypatch, tmp_path):
    from lemma.forwardtest import books

    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")
    whole = {b["rule"]: b for b in books.listing()}
    bot.DIR.mkdir(parents=True)
    broken = "watched_winners.json"
    (bot.DIR / broken).write_text(json.dumps({"days": "x", "positions": "x", "share": "x"}), encoding="utf-8")
    after = {b["rule"]: b for b in books.listing()}
    bad = [r for r, b in after.items() if b["state"] == "unreadable"]
    assert after.keys() == whole.keys() and len(bad) == 1
    assert after[bad[0]]["error"].startswith(bot.BROKEN) and after[bad[0]]["equity"] is None
    assert {r: b for r, b in after.items() if r != bad[0]} == {r: b for r, b in whole.items() if r != bad[0]}
    assert (bot.DIR / broken).read_text(encoding="utf-8").startswith('{"days": "x"')  # only read, never repaired here


def test_missing_data_is_a_wait_and_the_rest_is_an_error():
    from lemma.forwardtest.books import trouble

    assert trouble("RuntimeError: only 19 of 21 funds have their 2026-12-23 NAV") == {
        "error": None, "waits": "only 19 of 21 funds have their 2026-12-23 value"}
    assert trouble("ConnectionError: could not reach Yahoo.") == {"error": "could not reach Yahoo.", "waits": None}
    assert trouble("KeyError: 'days'")["error"] == "KeyError: 'days'"
    assert trouble("RuntimeError: nothing chosen for 2028: run scripts/x.py")["waits"] is None
    assert trouble(None) == {"error": None, "waits": None}


def test_an_account_that_cannot_be_read_is_never_replaced_by_a_blank_one(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")
    bot._write("some-book.json", {"cash": 1})
    f = tmp_path / "forward-bot" / "some-book.json"
    f.write_text('{"cash": ', encoding="utf-8")
    with pytest.raises(ValueError):
        bot._read("some-book.json", {})
    f.unlink()
    f.mkdir()  # an OSError that is not "no such file"
    with pytest.raises(OSError):
        bot._read("some-book.json", {})
    assert bot._read("new-book.json", {"cash": 5}) == {"cash": 5}
    (tmp_path / "forward-bot" / "state.json").write_text("{", encoding="utf-8")
    assert bot._read("state.json", {}) == {}

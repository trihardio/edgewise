"""Early exits on the forward bots' paper trades (forwardtest/early.py): each rule on made-up bars, the decision on closed
bars only, and a paper close end to end on a temporary ledger. No network, never the real ledger."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from edgewise.forwardtest import bot, broker, early
from edgewise.forwardtest.early import Tracker

H = 3_600
T = H * 480_000  # an hour's start
SYM = "BINANCE:AAAUSDT.P"


def feed(t: Tracker, bars, ref=None, fund=None):
    """(index, hit) of the first bar that ends the trade, else None. bars: (high, low, close)."""
    for i, (h, lo, c) in enumerate(bars):
        hit = t.bar(h, lo, c, None if ref is None else ref[i], 0.0 if fund is None else fund[i])
        if hit:
            return i, hit
    return None


# ── the rules, one at a time ─────────────────────────────────
def test_thesis_fires_on_a_close_beyond_the_far_edge_never_on_a_wick():
    t = Tracker("long", 100.0, 2.0, {"thesis": {"edge": "far"}}, "1h", [99.0, 100.0])
    i, (rule, detail) = feed(t, [(100.5, 98.5, 99.4), (100.0, 99.1, 99.2), (99.5, 98.7, 98.9)])
    assert (i, rule) == (2, "thesis") and detail == "thesis broken: 1h close 98.9 under zone bottom 99"


def test_thesis_short_and_the_zone_middle():
    t = Tracker("short", 100.0, 2.0, {"thesis": {"edge": "far"}}, "1d", [100.0, 101.0])
    assert feed(t, [(101.5, 99.5, 100.9), (101.4, 100.5, 101.2)])[1] == ("thesis", "thesis broken: 1d close 101.2 above zone top 101")
    t = Tracker("long", 100.0, 2.0, {"thesis": {"edge": "mid"}}, "1h", [98.0, 100.0])
    assert feed(t, [(100.2, 99.2, 99.1)]) is None  # above the middle (99)
    assert feed(t, [(99.5, 98.7, 98.9)])[1][1] == "thesis broken: 1h close 98.9 under zone middle 99"


def test_thesis_needs_a_zone():
    t = Tracker("long", 100.0, 2.0, {"thesis": {"edge": "far"}}, "1h", None)
    assert feed(t, [(100.0, 50.0, 60.0)]) is None


def test_stale_fires_only_at_its_bar_and_only_under_its_level():
    rules = {"stale": {"bars": 3, "min_r": 0.0}}
    bars = [(100.2, 99.8, 100.1)] * 3 + [(100.0, 99.5, 99.9), (100.0, 99.5, 99.7)]
    i, (rule, detail) = feed(Tracker("long", 100.0, 1.0, rules, "1d"), bars)
    assert (i, rule, detail) == (3, "stale", "stale: -0.10R after 3 1d bars (needs +0.00R)")  # bar 0 is the fill bar
    ok = [(100.2, 99.8, 100.1)] * 3 + [(100.4, 99.9, 100.3), (100.0, 99.0, 99.2)]  # +0.3R at bar 3, then never again
    assert feed(Tracker("long", 100.0, 1.0, rules, "1d"), ok) is None


def test_giveback_counts_the_best_from_closed_bars_not_a_limit_fill_bars_wick():
    rules = {"giveback": {"at_r": 0.5, "to_r": 0.0}}
    # the limit fill bar's high (+0.9R) may have printed before the fill: it does not count
    assert feed(Tracker("long", 100.0, 1.0, rules, "1h", market_fill=False), [(100.9, 99.9, 100.2), (100.3, 99.8, 99.9)]) is None
    # a market fill's bar does count
    hit = feed(Tracker("long", 100.0, 1.0, rules, "1h", market_fill=True), [(100.9, 99.9, 100.2), (100.3, 99.8, 99.9)])
    assert hit[0] == 1 and hit[1] == ("giveback", "give-back: reached +0.90R, 1h close back at -0.10R")
    # short: best is the low
    hit = feed(Tracker("short", 100.0, 1.0, rules, "1h"), [(100.1, 99.9, 100.0), (100.0, 99.4, 99.6), (100.1, 99.8, 100.05)])
    assert hit[0] == 2 and hit[1][0] == "giveback"


def test_fade_needs_the_gain_first_then_closes_in_a_row_against():
    rules = {"fade": {"after_r": 1.0, "closes": 2}}
    falling = [(100.0, 99.5, 99.8), (99.8, 99.4, 99.6), (99.6, 99.2, 99.4)]  # 2 closes against, never +1R
    assert feed(Tracker("long", 100.0, 1.0, rules, "1h"), falling) is None
    bars = [(100.0, 99.9, 100.0), (101.3, 100.0, 101.2), (101.2, 100.8, 100.9), (101.0, 100.5, 100.6)]
    i, (rule, detail) = feed(Tracker("long", 100.0, 1.0, rules, "1h"), bars)
    assert (i, rule, detail) == (3, "fade", "momentum fade: 2 1h closes against the trade after +1.30R")


def test_regime_fires_only_on_a_flip_against_the_side():
    rules = {"regime": {}}
    bars = [(100.0, 99.9, 100.0)] * 3
    with_side = [(101.0, 100.0), (100.5, 100.2), (99.0, 100.1)]  # above its EMA at the fill, then under
    i, (rule, detail) = feed(Tracker("long", 100.0, 1.0, rules, "1h"), bars, ref=with_side)
    assert (i, rule, detail) == (2, "regime", "regime flip: BTC 1h close 99 under its 50-bar EMA 100.1")
    against = [(99.0, 100.0)] * 3  # already against it at the fill: no flip
    assert feed(Tracker("long", 100.0, 1.0, rules, "1h"), bars, ref=against) is None
    i, (_, detail) = feed(Tracker("short", 100.0, 1.0, rules, "1d", ref="IHSG"), bars, ref=[(99.0, 100.0), (101.0, 100.0), (101.0, 100.0)])
    assert i == 1 and detail.startswith("regime flip: IHSG 1d close 101 above")


def test_funding_needs_the_cost_and_a_loss():
    rules = {"funding": {"min_r": 0.1}}
    bars = [(100.0, 99.9, 100.05), (100.1, 99.9, 100.02), (100.0, 99.8, 99.95)]
    i, (rule, detail) = feed(Tracker("long", 100.0, 1.0, rules, "1h"), bars, fund=[0.05, 0.12, 0.15])
    assert (i, rule, detail) == (2, "funding", "funding drag: 0.15R paid, 1h close at -0.05R")


# ── which trades, and switching it off ───────────────────────
def test_rules_run_only_on_bot_trades_of_a_listed_group_and_the_switches_turn_them_off():
    cfg = {"crypto": {"limit:swing": {"stale": {"bars": 3, "min_r": 0.0}, "thesis": {"edge": "far"}}}}
    p = {"market": "crypto", "setup": {"bot": {"run": "x"}, "spec": "limit:swing"}}
    assert set(early.rules_for(p, cfg, {"early": True})) == {"stale", "thesis"}
    assert early.rules_for(p, cfg, {"early": False}) == {}
    assert set(early.rules_for(p, cfg, {"early": True, "early_rules": {"thesis": False}})) == {"stale"}
    assert early.rules_for({**p, "setup": {"spec": "limit:swing"}}, cfg, {"early": True}) == {}  # Rassam's own trade
    assert early.rules_for({**p, "setup": {"bot": {}, "spec": "limit:intraday"}}, cfg, {"early": True}) == {}
    assert early.group({"setup": {"bot": {"run": "x"}, "spec": "strategies/x.yaml"}}) == "strategy"


def test_only_logged_rules_run_from_the_real_config():
    # No rule passed scripts/research/early_exits/PREREG.md. The one exception is B1 on crypto swing plans, run on
    # paper as a forward test with its gate not passed (D-182). Anything else here needs its own pass or decision.
    cfg = broker.early_cfg()
    assert cfg is not None and set(cfg) == {"crypto", "idx"}
    assert cfg == {"crypto": {"limit:swing": {"stale": {"bars": 3, "min_r": 0}}}, "idx": {}}


# ── the paper close, end to end ──────────────────────────────
@pytest.fixture
def world(monkeypatch, tmp_path):
    class W:
        path = tmp_path / "paper.json"

        def __init__(self):
            self.minutes = [(T - 60, 100.0, 100.0, 100.0, 100.0)]
            self.hours: list = []
            self.cfg = {"crypto": {"limit:intraday": {"thesis": {"edge": "far"}}}, "idx": {}}

        def add(self, k, *prices):
            for m, px in enumerate(prices):
                self.minutes.append((T + H * k + 60 * m, px, px, px, px))
            self.hours.append((T + H * k, prices[0], max(prices), min(prices), prices[-1]))

        def open(self, side="long"):
            up = 1 if side == "long" else -1
            broker.place(SYM, side, "market", 100.0 - 4 * up, 100.0 + 8 * up, now=T - 30, path=self.path)
            st = broker.load(self.path)
            st["orders"][0]["setup"] = {"bot": {"run": "r1"}, "spec": "limit:intraday", "tf": "1h", "kind": "intraday",
                                        "zone": sorted([100.0 - 3 * up, 100.0])}
            broker.save(st, self.path)

        def read(self, hours, minutes=0):
            return broker.snapshot(T + H * hours + 60 * minutes, self.path)

    w = W()

    def load(symbol, tf, start, *a):
        df = pd.DataFrame(w.hours, columns=["t", "open", "high", "low", "close"])
        df.index = pd.to_datetime(df.pop("t"), unit="s", utc=True)
        return df.assign(volume=1_000.0).astype(float)

    monkeypatch.setattr(early, "load_ohlcv", load)
    monkeypatch.setattr(broker, "early_cfg", lambda *a: w.cfg)
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(broker, "STORE", w.path)
    monkeypatch.setattr(bot, "LEDGER", w.path)  # bot.LEDGER is bound at import: without this, status() reads the live ledger
    monkeypatch.setattr(broker, "bars", lambda s, since, now: ([r for r in w.minutes if since <= r[0] <= now], 60))
    monkeypatch.setattr(broker, "_setup", lambda *a: None)
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0, "idx": 100_000_000.0})
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)
    return w


@pytest.mark.parametrize("side", ["long", "short"])
def test_a_bot_trade_closes_early_at_the_next_bars_open_with_its_reason(world, side):
    up = 1 if side == "long" else -1
    world.open(side)
    world.add(0, 100.0, 100.0 - 1 * up)        # fills at 100; the hour closes inside the zone
    world.add(1, 99.0 if up == 1 else 101.0, 100.0 - 3.5 * up)  # closes past the far edge (97 / 103), stop (96 / 104) untouched
    world.add(2, 100.0 - 3.2 * up, 100.0 - 2 * up)
    assert world.read(1, 59)["positions"]  # the bar that broke it is still forming: nothing yet
    snap = world.read(2, 1)
    assert not snap["positions"]
    t = broker.load(world.path)["trades"][-1]
    c = broker.costs(SYM, "crypto")
    assert t["reason"] == "early" and t["closed"] == T + 2 * H
    assert t["exit"] == pytest.approx(broker.slipped(100.0 - 3.2 * up, up == -1, c, "crypto"))
    edge = "under zone bottom 97" if up == 1 else "above zone top 103"
    assert t["detail"] == f"thesis broken: 1h close {100.0 - 3.5 * up:g} {edge}"
    assert t["stop"] == pytest.approx(100.0 - 4 * up)  # the stop was never moved


def test_the_protect_guard_runs_on_an_order_that_fills_in_the_same_sync(world, monkeypatch):
    # Before 2026-12-10 the guard was read only when a position existed before the sync, so a fresh fill skipped it.
    world.cfg = {"crypto": {}, "idx": {}}
    monkeypatch.setattr(broker, "guard_cfg", lambda *a: {"partials": [[1.0, 33]], "breakeven_at_r": 1.0})
    world.open()                         # fills at 100, stop 96 (1R = 4), target 108
    world.add(0, 100.0, 105.0, 99.5)     # +1R takes a third and moves the stop to 100, then 99.5 stops the rest there
    snap = world.read(0, 5)
    assert not snap["positions"]
    t = broker.load(world.path)["trades"][-1]
    assert t["reason"] == "stop" and len(t.get("parts") or []) == 1


def test_switched_off_it_only_has_its_stop_and_target(world):
    bot.save_settings(early=False)
    world.open()
    world.add(0, 100.0, 99.0)
    world.add(1, 99.0, 96.5)
    world.add(2, 96.8, 95.0)  # the stop at 96
    world.read(2, 2)
    t = broker.load(world.path)["trades"][-1]
    assert t["reason"] == "stop" and "detail" not in t


def test_the_walk_waits_for_a_bar_it_cannot_read_rather_than_skip_its_rule(world, monkeypatch):
    world.open()
    world.add(0, 100.0, 99.0)
    world.add(1, 99.0, 96.5)   # breaks the thesis at its close
    world.add(2, 96.8, 95.0)   # and the stop is hit in the next hour
    monkeypatch.setattr(early, "load_ohlcv", lambda *a: (_ for _ in ()).throw(OSError("offline")))
    snap = world.read(2, 2)
    p = snap["positions"][0]
    assert p["cursor"] <= T + H  # walked only to the first close it could not decide
    assert "early exits" in str(snap.get("errors"))


def test_a_reason_seen_on_bars_walked_before_the_rules_were_on_is_not_acted_on(world):
    world.cfg = {"crypto": {}, "idx": {}}
    world.open()
    world.add(0, 100.0, 99.0)
    world.add(1, 99.0, 96.5)   # past the far edge while no rule runs
    world.add(2, 96.8, 98.0)
    world.read(2, 59)
    world.cfg = {"crypto": {"limit:intraday": {"thesis": {"edge": "far"}}}, "idx": {}}
    world.add(3, 98.0, 98.5)   # back inside: nothing to act on
    snap = world.read(3, 59)
    assert snap["positions"] and snap["positions"][0].get("early", {}).get("t") is None


# ── the bot's settings ───────────────────────────────────────
def test_the_switch_is_on_by_default_and_only_known_rules_can_be_set(world):
    assert bot.settings()["early"] is True
    with pytest.raises(ValueError, match="No early rule"):
        bot.save_settings(early_rules={"stale": False})
    st = bot.status()
    assert st["early"] == {"on": True, "closed": 0, "rules": [{"id": "thesis", "label": "Thesis broken",
                                                               "groups": ["limit:intraday"], "on": True}]}
    bot.save_settings(early_rules={"thesis": False})
    assert bot.status()["early"]["rules"][0]["on"] is False


# ── broker._session ──────────────────────────────────────────
def test_a_daily_bar_is_its_own_utc_day_in_new_york_too():
    monday = pd.Timestamp("2021-12-06", tz="UTC").timestamp()  # SPY's daily bar stamp
    assert broker._session(monday, "us", daily=True) == "2021-12-06"
    assert broker._session(monday, "us") == "2021-12-05"  # read as an intraday stamp: Sunday evening in New York
    assert broker._session(monday, "idx", daily=True) == broker._session(monday, "idx") == "2021-12-06"
    jkt_midnight = pd.Timestamp("2021-12-06", tz="Asia/Jakarta").timestamp()  # a daily stamp in the exchange's own time
    ny_midnight = pd.Timestamp("2021-12-06", tz="America/New_York").timestamp()
    assert broker._session(jkt_midnight, "idx", daily=True) == broker._session(ny_midnight, "us", daily=True) == "2021-12-06"
    assert math.isfinite(monday)

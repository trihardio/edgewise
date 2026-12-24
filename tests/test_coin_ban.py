"""The coin do-not-hold list on paper (forwardtest/coin_ban.py) against the reviewer's ban step in round21/review_vetoes."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import coin_ban as cb
from lemma.forwardtest import flow_book as fb

HIS = json.loads((Path(__file__).parent / "fixtures" / "round21" / "coin_ban.json").read_text(encoding="utf-8"))
NOW = pd.Timestamp("2026-12-24 05:00", tz="UTC").timestamp()
TODAY = pd.Timestamp("2026-12-24", tz="UTC")
YESTERDAY = int(NOW // 86_400) - 1


@pytest.mark.parametrize("book", list(HIS))
def test_the_reviewers_weights_come_out_again(book):
    """Seven real days of 2025 and 2026: his flag data and the book's weights in, his weights out."""
    hit = 0
    for day in HIS[book]:
        rule = cb.pick(pd.Timestamp(day["day"], tz="UTC").timestamp())
        rows = pd.DataFrame(day["rows"], index=["base", "his", "rates", "grown"]).T
        bad = {s for s, r in rows.iterrows() if cb.why(r["rates"], r["grown"], rule)}
        got = cb.ban(rows["base"].astype(float), bad).reindex(rows.index, fill_value=0.0)
        assert (got - rows["his"].astype(float)).abs().max() < 2e-9, day["day"]
        hit += sum(rows["base"][s] > 0 for s in bad)
    assert hit >= 9


def test_freed_money_at_most_doubles_the_others_and_shorts_stay():
    w = pd.Series({"A": 0.4, "B": 0.05, "C": 0.05, "D": -0.3})
    assert cb.ban(w, {"A", "D"}).to_dict() == pytest.approx({"B": 0.1, "C": 0.1, "D": -0.3})  # 0.3 stays idle
    assert cb.ban(w, {"B"}).to_dict() == pytest.approx({"A": 0.4 * 0.5 / 0.45, "C": 0.05 * 0.5 / 0.45, "D": -0.3})
    assert cb.ban(w, {"A", "B", "C"}).to_dict() == {"D": -0.3}


def test_a_schedule_counts_once_served_and_stays_flat_after_its_end():
    f = {"start": 100, "seen": 103, "s": [10.0, 10.0, 10.0, 10.0, 12.0]}
    assert cb.growth(f, 102, 60) is None                        # not public yet
    assert cb.growth(f, 103, 60) == pytest.approx(0.2)          # the file ends before the 60 days do
    assert cb.growth(f, 200, 60) is None


def test_a_year_without_a_choice_stops():
    with pytest.raises(RuntimeError, match="2028"):
        cb.pick(pd.Timestamp("2028-01-01", tz="UTC").timestamp())


def hours(rate, last):
    return [{"ccy": "X", "lendingRate": str(rate), "rate": "9", "ts": str(int((last - pd.Timedelta(hours=k)).timestamp() * 1000))}
            for k in range(100)]


def test_a_late_loan_rate_is_an_error(monkeypatch):
    monkeypatch.setattr(cb, "_okx", lambda path, **p: hours(0.5, TODAY + pd.Timedelta(hours=4)))
    assert cb.loan("X", TODAY) == [0.5, 0.5, 0.5]
    monkeypatch.setattr(cb, "_okx", lambda path, **p: hours(0.5, TODAY - pd.Timedelta(hours=2)))
    with pytest.raises(RuntimeError, match="not complete"):
        cb.loan("X", TODAY)


@pytest.fixture
def live(tmp_path, monkeypatch):
    """The three live books have traded today; SAGA unlocks half its supply, BARD costs 200% to borrow, OKX does not lend SAGA."""
    names = ["AAVEUSDT", "BARDUSDT", "SAGAUSDT", "1000PEPEUSDT", "BTCUSDT"]
    base = pd.Series([0.1, 0.1, 0.1, 0.2, -0.5], names)
    state = {"rate": {"BARD": 2.0}, "asked": []}
    slugs = {f"s{i}": [f"g{i}", f"C{i}"] for i in range(cb.MIN_FILES)} | {"saga": ["saga-2", "SAGA"], "aave": ["aave", "AAVE"]}

    def okx(path, **p):
        if state["rate"] is None:
            raise RuntimeError("OKX is down")
        if path == "lending-rate-summary":
            return [{"ccy": c} for c in ["", "AAVE", "BARD", "PEPE", *(f"L{i}" for i in range(cb.MIN_LENT))]]
        state["asked"].append(p["ccy"])
        return hours(state["rate"].get(p["ccy"], 0.01), TODAY + pd.Timedelta(hours=4))

    def read(name):
        if name.startswith("days/"):
            return {s: ["etag", 0.0] for s in slugs}
        if name.startswith("now/"):
            return {"seen": 0, "start": YESTERDAY - 5, "s": [10.0] * 20 + [15.0 if name == "now/saga.json" else 10.0] * 80}
        return None

    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(cb, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(cb, "_okx", okx)
    monkeypatch.setattr(cb, "BASE", dict.fromkeys(cb.FILES, lambda now: base))
    monkeypatch.setattr(cb.time, "time", lambda: NOW)
    monkeypatch.setattr(cb.u, "_load", read)
    monkeypatch.setattr(cb.u, "CONFIG", {"coins": slugs})
    monkeypatch.setattr(cb.u, "_gecko", lambda ids: [{"id": x, "current_price": 1.0} for x in ids])
    monkeypatch.setattr(fb, "coins", lambda: names)
    monkeypatch.setattr(fb, "prices", lambda: dict.fromkeys(names, 1.0))
    monkeypatch.setattr(fb, "paid", lambda *a: {})
    for file in cb.LIVE.values():
        (tmp_path / file).write_text(json.dumps({"last": NOW - 60}), encoding="utf-8")
    return state


def ledger(tmp_path, name):
    return json.loads((tmp_path / cb.FILES[name]).read_text(encoding="utf-8"))


def test_tick_trades_the_live_target_without_the_banned_coins(live, tmp_path):
    before = {f: (tmp_path / f).read_bytes() for f in cb.LIVE.values()}
    cb.tick(NOW)
    for name in cb.FILES:
        L = ledger(tmp_path, name)
        assert L["error"] is None
        assert {s: p["weight"] for s, p in L["positions"].items()} == pytest.approx(
            {"AAVEUSDT": 0.5 / 3, "1000PEPEUSDT": 1 / 3, "BTCUSDT": -0.5}, abs=2e-3)
    assert {f: (tmp_path / f).read_bytes() for f in before} == before  # the live ledgers are only read
    assert live["asked"] == ["AAVE", "BARD", "PEPE"]                   # each coin once a day for the three accounts together
    s = cb.status()
    assert [x["removed_today"] for x in s] == [2, 2, 2] and set(s[0]["removed"]) == {"BARDUSDT", "SAGAUSDT"}
    assert [(x["tier"], x["halt_pct"]) for x in s] == [("MOONSHOT", 21.0), ("MOONSHOT", 15.0), ("MOONSHOT", 18.0)]
    kept = json.loads((tmp_path / "cache/2026-12-24.json").read_text(encoding="utf-8"))
    assert kept["borrow"]["BARD"] == [2.0] * 3 and kept["unlock"]["SAGA"] == 0.5


def test_a_dead_feed_is_an_error_not_an_empty_list(live, tmp_path):
    live["rate"] = None
    cb.tick(NOW)
    L = ledger(tmp_path, cb.LEAN)
    assert "OKX is down" in L["error"] and not L["positions"] and L["last"] is None
    assert [x["removed_today"] for x in cb.status()] == [None] * 3


def test_it_waits_for_the_live_book(live, tmp_path):
    (tmp_path / cb.LIVE[cb.FLOW]).write_text(json.dumps({"last": NOW - 86_400}), encoding="utf-8")
    cb.tick(NOW)
    assert not (tmp_path / cb.FILES[cb.FLOW]).exists() and (tmp_path / cb.FILES[cb.LEAN]).exists()

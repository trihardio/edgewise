"""Discount Snapback gives the lab's facts, forecasts, costs and swaps, and refuses an evening without fresh NAVs."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_discount as ud

FIX = Path(__file__).parent / "fixtures/round19"
DAYS = ["2025-07-01", "2025-12-15", "2026-12-21"]


@pytest.fixture(scope="module")
def lab():
    with np.load(FIX / "us_discount_scores.npz") as z:
        return dict(z)


@pytest.mark.parametrize("day", DAYS)
def test_same_facts_and_costs_as_the_lab(day):
    """The lab's own code ran on this 16-fund panel; ours sees only the days up to `day`."""
    with np.load(FIX / "us_discount_panel.npz") as z:
        days, funds = pd.DatetimeIndex(z["days"].astype("datetime64[D]")).as_unit("ns"), z["funds"]
        x = {k: pd.DataFrame(z[k], days, funds).loc[:day] for k in ("C", "A", "H", "L", "V", "N", "NA")}
        want, spread = z[f"facts_{day}"], z[f"spread_{day}"]
    d = pd.Timestamp(day)
    got = ud.facts(x, [d])[d][list(ud.model()["facts"])].reindex(funds)
    np.testing.assert_allclose(got, want, atol=1e-6)
    np.testing.assert_allclose(ud.spreads(x).loc[d], spread, atol=1e-12)


@pytest.mark.parametrize("day", DAYS)
def test_same_forecasts_as_lightgbm(lab, day):
    f = pd.DataFrame(lab[f"facts_{day}"], lab["funds"], ud.model()["facts"]).dropna()
    want = pd.Series(lab[f"mix_{day}"], lab["funds"]).dropna()
    assert len(f) > 150
    pd.testing.assert_series_equal(ud.forecast(f), want, check_names=False, rtol=0, atol=1e-12)


def test_same_swaps_as_the_lab(lab):
    for day, book in json.loads((FIX / "us_discount_lab_book.json").read_text(encoding="utf-8")).items():
        s = pd.Series(lab[f"mix_{day}"], lab["funds"]).dropna()
        sell, buy = ud.pick(s, pd.Series(lab[f"spread_{day}"], lab["funds"]), book["held"])
        assert sell and sorted(set(book["held"]) - set(sell) | set(buy)) == book["after"], day


def test_reverse_split_rescales_only_the_old_navs():
    days = pd.bdate_range("2026-01-01", periods=120)
    close = pd.Series(9.0, days)
    nav = pd.DataFrame({"close": np.where(np.arange(120) < 80, 2.5, 10.0)}, days).assign(**{"adj close": lambda d: d["close"]})
    assert (ud.repair(close, nav) == 10.0).all().all()
    assert ud.repair(close, nav * 0 + 10.0)["close"].eq(10.0).all()


def test_late_or_stale_navs_raise(monkeypatch):
    funds, day = [f"F{i}" for i in range(24)], pd.Timestamp("2026-12-21")
    bars = pd.DataFrame({"close": [1.0, 1.1, 1.1]}, pd.DatetimeIndex(["2026-12-17", "2026-12-18", "2026-12-21"]))
    monkeypatch.setattr(sb, "yahoo", lambda syms, start: {s: bars.iloc[:2] for s in syms})
    with pytest.raises(RuntimeError, match="only 0 of 2"):
        ud.fetch(funds, day)
    monkeypatch.setattr(sb, "yahoo", lambda syms, start: {s: bars for s in syms})
    with pytest.raises(RuntimeError, match="same as the day before"):
        ud.fetch(funds, day)


def test_orders_carry_quote_and_cost(lab, monkeypatch, tmp_path):
    """From cash: ten equal buys, each with the quote seen and the spread that `slip` will charge."""
    day = pd.Timestamp("2026-12-21")
    f = pd.DataFrame(lab["facts_2026-12-21"], lab["funds"], ud.model()["facts"]).dropna().assign(q=-0.1)
    sp = pd.DataFrame([lab["spread_2026-12-21"]], [day], lab["funds"])
    one = pd.DataFrame(1.0, [day], lab["funds"])
    monkeypatch.setattr(ud, "CACHE", tmp_path)
    monkeypatch.setattr(ud, "fetch", lambda funds, session: ({}, {}))
    monkeypatch.setattr(ud, "panel", lambda p, n: {"C": one, "N": one.reindex([day - pd.Timedelta(days=3), day]).fillna({lab["funds"][0]: 1.0})})
    monkeypatch.setattr(ud, "facts", lambda x, days: {day: f})
    monkeypatch.setattr(ud, "spreads", lambda x: sp)
    monkeypatch.setattr(ud, "quote", lambda s: {"bid": 9.99, "ask": 10.01})
    got = ud.decide(day, copy.deepcopy(sb.BLANK) | {"cash": 1e5, "equity": 1e5})
    assert len(got) == ud.K and {o["buy"] for o in got} == {0.1} and {o["at"] for o in got} == {"close"}
    assert ud.waiting(tmp_path, day)["funds"] == [lab["funds"][0]] and ud.waiting(tmp_path, day + pd.Timedelta(days=1))["funds"] is None
    assert got[0]["ask"] == 10.01 and ud.slip(got[0]["sym"], 10.0) == pytest.approx(5 * got[0]["spread_charged"], abs=1e-4)
    assert len((tmp_path / "quotes.csv").read_text(encoding="utf-8").splitlines()) == ud.K + 1
    cheap, dear = min(lab["funds"], key=sp.loc[day].get), max(lab["funds"], key=sp.loc[day].get)  # never under the 0.45% really seen
    assert sp.loc[day, cheap] < 0.0045 < sp.loc[day, dear]
    assert ud.slip(cheap, 10.0) == pytest.approx(0.0225) and ud.slip(dear, 10.0) == pytest.approx(5 * sp.loc[day, dear], abs=1e-4)


# ── late NAVs ──
def ny(text: str) -> float:
    return pd.Timestamp(text, tz="America/New_York").timestamp()


CHECKED = "2026-12-21"                                           # a Monday; its orders fill at Tuesday's close
LEDGER = {"since": 1.0, "last": CHECKED, "checked": CHECKED, "equity": 1e5, "cash": 1e3, "peak": 1e5, "made": ny("2026-12-21 21:30"), "late": 1, "next_try": 0.0, "error": None, "killed": None,
          "positions": {"AVK": {"qty": 1009.0, "paid": 9999.32, "got": 0.0, "day": CHECKED, "stop": None, "entry": 9.9101, "price": 9.91, "open": 9.89, "weight": 0.1}},
          "orders": [{"sym": "ETY", "sell": 1.0, "at": "close", "waits": True}, {"sym": "AVK", "at": "close", "buy": 0.1}],
          "trades": [{"sym": "GOF", "exit": 8.2, "pnl": 1.0}], "days": [{"day": CHECKED, "equity": 1e5}]}  # as the book wrote it before the repair


@pytest.fixture
def evening(monkeypatch, tmp_path):
    """The book on 21 December has its orders; TYG and MHF still showed the NAV of the 18th. `new`: the NAV Yahoo gives TYG now."""
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(ud, "CACHE", tmp_path)
    monkeypatch.setattr(sb, "tick", lambda b, now=None: None)
    bot._write(ud.BOOK.file, LEDGER)
    world = {"new": 42.0, "asked": [], "decided": 0}
    ud.remember(tmp_path, pd.Timestamp(CHECKED), ny("2026-12-22 03:00"), ["MHF", "TYG"])

    def yahoo(syms, start):
        world["asked"].append(sorted(syms))
        if world["new"] is None:
            raise OSError("no connection")
        days = pd.DatetimeIndex(["2026-12-18", CHECKED])
        return {s: pd.DataFrame({"close": [42.0, world["new"] if s == "XTYGX" else 42.0]}, days) for s in syms}

    def decide(session, ledger, second=False):
        assert second
        world["decided"] += 1
        assert str(session.date()) == CHECKED and ledger["positions"] == LEDGER["positions"]
        ud.remember(tmp_path, pd.Timestamp(CHECKED), world["now"], ["MHF"])
        return [{"sym": "TYG", "at": "close", "buy": 0.1}]

    def look(when):
        world["now"] = ny(when)
        ud.tick(world["now"])
        return bot._read(ud.BOOK.file, {})

    monkeypatch.setattr(sb, "yahoo", yahoo)
    monkeypatch.setattr(ud, "decide", decide)
    return world, look


def test_a_late_nav_makes_the_book_decide_again_and_nothing_else_changes(evening):
    world, look = evening
    assert look("2026-12-22 03:20") == LEDGER and world["asked"] == []          # half an hour has not passed
    assert look("2026-12-22 03:31") == LEDGER and world["asked"] == [["XMHFX", "XTYGX"]] and world["decided"] == 0
    world["new"] = 43.0
    look("2026-12-22 03:40")
    assert world["decided"] == 0
    L = look("2026-12-22 04:02")
    assert [o["sym"] for o in L["orders"]] == ["ETY", "TYG"] and L["made"] == ny("2026-12-22 04:02")  # the sale that waits stays
    assert {k: v for k, v in L.items() if k not in ("orders", "made")} == {k: v for k, v in LEDGER.items() if k not in ("orders", "made")}
    look("2026-12-22 04:40")
    assert world["asked"][-1] == ["XMHFX"] and world["decided"] == 1


def test_a_held_fund_missing_from_a_second_read_is_an_error_not_a_sale():
    last = pd.Series({"VKI": 9.0, "TYG": 42.0})
    ud.all_read(["VKI", "TYG"], last, last)
    with pytest.raises(RuntimeError, match="VKI"):
        ud.all_read(["VKI", "TYG"], last.drop("VKI"), last)
    with pytest.raises(RuntimeError, match="TYG"):
        ud.all_read(["VKI", "TYG"], last, last.replace(42.0, float("nan")))


def test_no_new_orders_in_the_last_15_minutes_or_from_a_failed_look(evening):
    world, look = evening
    world["new"] = None
    assert look("2026-12-22 10:00") == LEDGER
    n = len(world["asked"])
    look("2026-12-22 10:10")
    assert len(world["asked"]) == n                                             # tried again after half an hour, not at once
    world["new"] = 43.0
    assert look("2026-12-22 15:45") == LEDGER and world["decided"] == 0
    assert look("2026-12-22 15:44")["orders"][-1]["sym"] == "TYG"


def test_over_a_holiday_it_looks_on_until_the_real_close():
    """The orders of 24 December fill on Monday 28 December; before that day the market shuts at 13:00."""
    assert ud.last_moment(pd.Timestamp("2026-12-24")) == ny("2026-12-28 15:45") and ud.last_moment(pd.Timestamp("2026-12-23")) == ny("2026-12-24 12:45")


def test_without_a_note_of_the_late_funds_it_decides_again_once(evening):
    world, look = evening
    (ud.CACHE / "waiting.json").unlink()
    look("2026-12-22 10:00")
    look("2026-12-22 10:05")
    assert world["decided"] == 1 and world["asked"] == []


def test_a_stopped_book_or_another_session_is_left_alone(evening):
    world, look = evening
    world["new"] = 43.0
    assert look("2026-12-22 22:00") == LEDGER                                   # after that close the book's own look comes first
    asleep = LEDGER | {"made": ny("2026-12-18 21:30"), "orders": []}            # too late to decide on Monday: nothing is ordered after all
    bot._write(ud.BOOK.file, asleep)
    assert look("2026-12-22 10:00") == asleep
    bot._write(ud.BOOK.file, LEDGER | {"killed": CHECKED})
    look("2026-12-22 10:00")
    assert world["decided"] == 0 and world["asked"] == []

"""The shared paper account for daily stock books: fills, costs, stops, price limits, splits and the late rule."""

from __future__ import annotations

import copy
from dataclasses import replace
from datetime import datetime

import pandas as pd
import pytest

from lemma.forwardtest import stock_book as sb

DAYS = pd.DatetimeIndex(["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17"])  # Monday to Thursday


def bars(rows, **extra):
    d = pd.DataFrame(rows, index=DAYS[: len(rows)], columns=["open", "high", "low", "close"], dtype=float)
    return d.assign(volume=1e6, prev=d["close"].shift(1), div=0.0, split=0.0).assign(**extra)


FLAT = bars([[1000, 1000, 1000, 1000]] * 4)


def at(day, hour, venue="idx"):
    return datetime.fromisoformat(f"{day}T{hour:02}:00").replace(tzinfo=sb.VENUE[venue]["tz"]).timestamp()


def book(frames, orders, venue="idx", **kw):
    get = lambda syms, start: {s: f for s, f in ({sb.VENUE[venue]["index"]: FLAT} | frames).items() if s in syms}
    return sb.Book(rule="t", file="t.json", venue=venue, decide=lambda d, L: copy.deepcopy(orders.get(d.date().isoformat(), [])),
                   halt_pct=20, tier="WIN", tested={}, equity0=1e8, bars=get, **kw)


def run(b, *times):
    L = copy.deepcopy(sb.BLANK)
    for t in times:
        sb.advance(b, L, t)
    return L


def test_buys_at_the_next_open_with_lot_tick_and_fee():
    f = {"A.JK": bars([[1000] * 4, [1010, 1050, 1000, 1040], [1040] * 4, [1040] * 4])}
    b = book(f, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.1}]})
    L = run(b, at("2026-12-14", 19))
    assert L["cash"] == 1e8 and len(L["orders"]) == 1 and not L["positions"]
    sb.advance(b, L, at("2026-12-15", 19))
    p = L["positions"]["A.JK"]
    assert p["qty"] == 9800                                       # 10m / (1015 x 1.0015) in lots of 100
    assert L["cash"] == pytest.approx(1e8 - 9800 * 1015 * 1.0015)
    assert L["equity"] == pytest.approx(L["cash"] + 9800 * 1040)


def test_stop_fills_at_the_worse_of_open_and_stop():
    f = {"A.JK": bars([[1000] * 4, [1000, 1000, 960, 990], [930, 935, 925, 930], [930] * 4])}
    b = book(f, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.1, "stop_dist": 50}]})
    L = run(b, at("2026-12-14", 19), at("2026-12-15", 19), at("2026-12-16", 19))
    assert not L["positions"] and L["trades"][0]["why"] == "stop"
    assert L["trades"][0]["exit"] == 925                          # opened at 930 under the 950 stop, less one tick


def test_limit_up_buy_lapses_and_limit_down_sale_waits():
    up = bars([[1000] * 4, [1250] * 4, [1250] * 4, [1250] * 4])
    down = bars([[1000] * 4, [1000] * 4, [930] * 4, [930, 960, 930, 950]])  # 930 is the lower limit after 1,000
    b = book({"U.JK": up, "D.JK": down}, {
        "2026-12-14": [{"sym": "U.JK", "at": "open", "buy": 0.1}, {"sym": "D.JK", "at": "open", "buy": 0.1}],
        "2026-12-15": [{"sym": "D.JK", "at": "open", "sell": 1.0}]})
    L = run(b, *[at(d, 19) for d in ("2026-12-14", "2026-12-15", "2026-12-16")])
    assert "U.JK" not in L["positions"] and "D.JK" in L["positions"] and L["orders"][0]["waits"]
    sb.advance(b, L, at("2026-12-17", 19))
    assert not L["positions"] and L["trades"][0]["closed"] == "2026-12-17"


def test_no_orders_once_the_next_session_has_opened():
    b = book({"A.JK": FLAT}, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.1}]})
    L = run(b, at("2026-12-15", 10))                              # the Mac woke up an hour after the open
    assert L["late"] == 1 and not L["orders"] and L["since"] is None


def test_split_dividend_target_and_closing_order():
    f = {"A": bars([[100] * 4, [100] * 4, [50] * 4, [50] * 4], split=[0, 0, 2.0, 0], div=[0, 0, 0, 1.0]).assign(prev=[None, 100, 50, 50])}
    b = book(f, {"2026-12-14": [{"sym": "A", "at": "close", "to": 0.5}], "2026-12-16": [{"sym": "A", "at": "open", "to": 0.0}]}, venue="us")
    L = run(b, *[at(d, 19, "us") for d in ("2026-12-14", "2026-12-15")])
    q = L["positions"]["A"]["qty"]
    sb.advance(b, L, at("2026-12-16", 19, "us"))
    assert L["positions"]["A"]["qty"] == 2 * q and L["equity"] == pytest.approx(1e8, rel=1e-3)
    sb.advance(b, L, at("2026-12-17", 19, "us"))
    assert not L["positions"] and L["trades"][0]["pnl"] > 2 * q * 0.8  # the dividend came in before the opening sale


def test_a_big_fall_ends_the_book_and_sells_everything():
    f = {"A.JK": bars([[1000] * 4, [1000] * 4, [940, 940, 930, 930], [930] * 4])}
    b = replace(book(f, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 1.0}]}), halt_pct=5)
    L = run(b, *[at(d, 19) for d in ("2026-12-14", "2026-12-15", "2026-12-16")])
    assert L["killed"] == "2026-12-16" and L["orders"][0]["why"] == "stop rule"
    sb.advance(b, L, at("2026-12-17", 19))
    assert sb.L_done(L)


def test_an_add_lifts_the_stop_to_the_first_open_and_slots_hold():
    a = bars([[1000] * 4, [1000, 1100, 1000, 1100], [1100, 1100, 1050, 1090], [1090, 1090, 990, 995]])
    b = book({"A.JK": a, "B.JK": FLAT}, {
        "2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.2, "stop_dist": 100, "slots": 1}],
        "2026-12-15": [{"sym": "A.JK", "at": "open", "buy": 0.1, "stop_to_open": True, "slots": 1},
                       {"sym": "B.JK", "at": "open", "buy": 0.2, "slots": 1}]})
    L = run(b, *[at(d, 19) for d in ("2026-12-14", "2026-12-15")])
    assert L["positions"]["A.JK"]["stop"] == 900
    sb.advance(b, L, at("2026-12-16", 19))
    assert list(L["positions"]) == ["A.JK"] and L["positions"]["A.JK"]["stop"] == 1000
    sb.advance(b, L, at("2026-12-17", 19))
    assert L["trades"][0]["exit"] == 995                          # the 1,000 stop, less one 5-rupiah tick


def test_a_fall_past_the_price_limit_is_a_data_fault_not_a_loss():
    f = {"A.JK": bars([[1000] * 4, [1000] * 4, [80] * 4, [80] * 4])}
    b = book(f, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.1}]})
    L = run(b, at("2026-12-14", 19), at("2026-12-15", 19))
    with pytest.raises(RuntimeError, match="price limit"):
        sb.advance(b, L, at("2026-12-16", 19))


def test_a_target_is_a_share_of_the_account_at_the_opening_prices():
    f = {"A": bars([[100] * 4, [100] * 4, [120] * 4, [120] * 4]), "B": bars([[100] * 4] * 4)}
    half = [{"sym": s, "at": "open", "to": 0.5} for s in "AB"]
    b = book(f, {"2026-12-14": half, "2026-12-15": half}, venue="us")
    L = run(b, *[at(d, 19, "us") for d in ("2026-12-14", "2026-12-15", "2026-12-16")])
    assert L["positions"]["A"]["weight"] == pytest.approx(0.5, abs=1e-3)  # not 0.545: A opened 20% higher


def test_a_closing_book_may_decide_until_just_before_the_close():
    b = book({"A": FLAT}, {"2026-12-14": [{"sym": "A", "at": "close", "to": 0.5}]}, venue="us", until="close")
    assert run(b, at("2026-12-15", 15, "us"))["orders"] and run(b, at("2026-12-15", 16, "us"))["late"] == 1


@pytest.mark.parametrize("traded", [True, False])
def test_a_day_yahoo_lost_from_the_jakarta_index_is_still_played(monkeypatch, traded):
    """22 December 2026: ^JKSE had no bar, the stocks did. The exchange's own summary says whether it was a session."""
    monkeypatch.setattr(sb, "was_session", lambda day: traded and day == DAYS[1])
    f = {"^JKSE": FLAT.drop(DAYS[1]), "A.JK": bars([[1000] * 4, [1010, 1050, 1000, 1040], [1040] * 4, [1040] * 4])}
    b = book(f, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.1}]})
    L = run(b, at("2026-12-14", 19), at("2026-12-16", 9))  # the next session has opened
    assert ("A.JK" in L["positions"]) is traded and len(L["orders"]) == (not traded)

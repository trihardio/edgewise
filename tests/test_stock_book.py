"""The shared paper account for daily stock books: fills, costs, stops, price limits, splits and the late rule."""

from __future__ import annotations

import copy
import sys
from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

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


def test_a_watch_board_fall_of_ten_percent_is_real_and_does_not_freeze_the_account():
    f = {"A.JK": bars([[1000] * 4, [1000] * 4, [900] * 4, [900] * 4])}  # under the 7% limit of the main board
    b = book(f, {"2026-12-14": [{"sym": "A.JK", "at": "open", "buy": 0.1}]})
    L = run(b, *[at(d, 19) for d in ("2026-12-14", "2026-12-15", "2026-12-16")])
    assert L["positions"]["A.JK"]["price"] == 900


def test_a_target_is_a_share_of_the_account_at_the_opening_prices():
    f = {"A": bars([[100] * 4, [100] * 4, [120] * 4, [120] * 4]), "B": bars([[100] * 4] * 4)}
    half = [{"sym": s, "at": "open", "to": 0.5} for s in "AB"]
    b = book(f, {"2026-12-14": half, "2026-12-15": half}, venue="us")
    L = run(b, *[at(d, 19, "us") for d in ("2026-12-14", "2026-12-15", "2026-12-16")])
    assert L["positions"]["A"]["weight"] == pytest.approx(0.5, abs=1e-3)  # not 0.545: A opened 20% higher


def test_a_waiting_target_forgets_the_old_sale_when_the_price_has_fallen_below_it():
    f = {"A": bars([[100] * 4, [100] * 4, [100] * 4, [60] * 4]).assign(volume=[1e6, 1e6, 0, 1e6])}  # nobody trades on Wednesday
    b = book(f, {"2026-12-14": [{"sym": "A", "at": "open", "to": 0.5}], "2026-12-15": [{"sym": "A", "at": "open", "to": 0.45}]}, venue="us")
    L = run(b, at("2026-12-14", 19, "us"), at("2026-12-15", 19, "us"))
    before = L["positions"]["A"]["qty"]
    sb.advance(b, L, at("2026-12-16", 19, "us"))
    assert L["orders"] and L["orders"][0]["waits"]
    sb.advance(b, L, at("2026-12-17", 19, "us"))
    assert not L["trades"] and L["positions"]["A"]["qty"] > before
    assert L["positions"]["A"]["weight"] == pytest.approx(0.45, abs=2e-3)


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


@pytest.mark.parametrize("gone", [False, True])
def test_a_day_yahoo_lost_is_rebuilt_from_hourly_bars(monkeypatch, gone):
    """22 December 2026: every US name had no close in the evening, and no bar at all once the next session had opened."""
    nan, days = float("nan"), pd.DatetimeIndex(["2026-12-21", "2026-12-22", "2026-12-23"])
    daily = pd.DataFrame({"Open": [10.0, 11.0, 12.0], "High": [12.0] * 3, "Low": [9.0] * 3, "Close": [10.5, nan, 12.5], "Volume": [1e6] * 3,
                          "Dividends": [0.0] * 3, "Stock Splits": [0.0] * 3}, days)
    hourly = pd.DataFrame({"Open": [11.0, 11.2], "High": [11.3, 11.6], "Low": [10.9, 11.1], "Close": [11.2, 11.4], "Volume": [4e5, 5e5],
                           "Dividends": [0.07, 0.0], "Stock Splits": [0.0, 0.0]}, pd.DatetimeIndex(["2026-12-22 14:30", "2026-12-22 20:30"], tz="UTC"))
    asked = []

    def download(syms, **kw):
        asked.append(kw.get("interval"))
        if kw.get("interval") == "1h":
            none = pd.DataFrame(nan, hourly.index, ["Open", "High", "Low", "Close", "Adj Close", "Volume"])
            return pd.concat({"SPY": hourly, "GONE": none}, axis=1)  # as Yahoo answers for a fund without hourly bars
        return pd.concat({s: daily.drop(days[1]) if gone else daily for s in syms}, axis=1)

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=download))
    got = sb.yahoo(["SPY", "GONE"], days[0])
    spy = got["SPY"]
    assert spy["close"].tolist() == [10.5, 11.4, 12.5] and spy["prev"].tolist()[1:] == [10.5, 11.4] and spy["open"].iloc[1] == 11.0
    assert (spy["high"].iloc[1], spy["div"].iloc[1], spy["volume"].iloc[1]) == ((11.6, 0.07, 9e5) if gone else (12.0, 0.0, 1e6))
    assert list(got["GONE"].index) == [days[0], days[2]]            # nothing to rebuild it from: the day stays out, as before
    assert asked == [None, "1h"]


def test_one_name_that_kept_the_day_does_not_stop_the_repair(monkeypatch):
    """22 December 2026: one fund still had its bar, SPY and the rest did not."""
    days = pd.DatetimeIndex(["2026-12-21", "2026-12-22", "2026-12-23"])
    cols = ["Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
    daily = pd.DataFrame([[10.0, 12.0, 9.0, 10.5, 1e6, 0.0, 0.0]] * 3, days, cols)
    hourly = pd.DataFrame([[11.0, 11.6, 10.9, 11.4, 5e5, 0.0, 0.0]], pd.DatetimeIndex(["2026-12-22 20:30"], tz="UTC"), cols)

    def download(syms, **kw):
        if kw.get("interval") == "1h":
            return pd.concat({s: hourly for s in syms}, axis=1)
        return pd.concat({s: daily if s == "KEPT" else daily.drop(days[1]) for s in syms}, axis=1)

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=download))
    got = sb.yahoo(["SPY", "IWM", "KEPT"], days[0])
    assert got["SPY"]["close"].tolist() == [10.5, 11.4, 10.5] and got["KEPT"]["close"].tolist() == [10.5] * 3


@pytest.mark.parametrize(("lost", "want"), [("2026-12-24", 100.0), ("2026-12-23", 99.0)])
def test_a_rebuilt_day_has_an_adjusted_close(monkeypatch, lost, want):
    """24 December 2026: SPY's close was rebuilt but its adjusted close stayed empty, and both Leveraged Engines stopped."""
    days = pd.DatetimeIndex(["2026-12-22", "2026-12-23", "2026-12-24"])
    cols = ["Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends", "Stock Splits"]
    daily = pd.DataFrame([[100.0, 100.0, 100.0, 100.0, 99.0, 1e6, 0.0, 0.0], [100.0, 100.0, 100.0, 100.0, 99.0, 1e6, 0.0, 0.0],
                          [100.0, 100.0, 100.0, 100.0, 100.0, 1e6, 1.0, 0.0]], days, cols)  # 1 dollar paid on the 24th
    daily.loc[lost, ["Close", "Adj Close"]] = float("nan")
    hourly = pd.DataFrame([[100.0, 100.0, 100.0, 100.0, 5e5, 0.0, 0.0]], pd.DatetimeIndex([f"{lost} 17:30"], tz="UTC"), [c for c in cols if c != "Adj Close"])
    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(
        download=lambda syms, **kw: pd.concat({s: hourly if kw.get("interval") == "1h" else daily for s in syms}, axis=1)))
    assert sb.yahoo(["SPY"], days[0])["SPY"]["adj close"][lost] == pytest.approx(want)


@pytest.mark.parametrize(("quoted", "want"), [("2026-12-24 18:00", 38.77), ("2026-12-28 21:00", 39.91)])
def test_a_day_without_its_last_hour_closes_at_the_quote(monkeypatch, quoted, want):
    """24 December 2026, a half day: the hourly bars ended at 12:30 and SOXL was booked at 39.91, not 38.77. A quote of a later day is no help."""
    days = pd.DatetimeIndex(["2026-12-23", "2026-12-24"])
    cols = ["Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
    daily = pd.DataFrame([[36.5, 40.2, 36.4, 40.05, 1e6, 0.0, 0.0], [39.45, float("nan"), float("nan"), float("nan"), float("nan"), 0.0, 0.0]], days, cols)
    hourly = pd.DataFrame([[39.45, 40.5, 39.4, 40.08, 5e5, 0.0, 0.0], [40.08, 40.1, 39.8, 39.91, 5e5, 0.0, 0.0]],
                          pd.DatetimeIndex(["2026-12-24 15:30", "2026-12-24 16:30"], tz="UTC"), cols)
    quote = {"regularMarketPrice": 38.77, "regularMarketTime": int(pd.Timestamp(quoted, tz="UTC").timestamp())}
    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(
        download=lambda syms, **kw: pd.concat({s: hourly if kw.get("interval") == "1h" else daily for s in syms}, axis=1),
        Ticker=lambda s: SimpleNamespace(get_history_metadata=lambda: quote)))
    bar = sb.yahoo(["SOXL"], days[0])["SOXL"].loc["2026-12-24"]
    assert bar["close"] == want and bar["low"] <= bar["close"] <= bar["high"]


def test_new_york_closes_early_before_christmas():
    at_close = book({}, {}, venue="us", until="close")
    ends = [datetime.fromtimestamp(sb.next_open(at_close, pd.Timestamp(d)), sb.VENUE["us"]["tz"]) for d in ("2026-12-22", "2026-12-23")]
    assert [(e.day, e.hour, e.minute) for e in ends] == [(23, 15, 45), (24, 12, 45)]


def test_christmas_is_no_new_york_session():
    us, ny = book({}, {}, venue="us"), sb.VENUE["us"]["tz"]
    on_saturday = datetime(2026, 12, 26, 12, tzinfo=ny).timestamp()
    assert sb.session_due(us, on_saturday) == pd.Timestamp("2026-12-24")
    assert datetime.fromtimestamp(sb.next_open(us, pd.Timestamp("2026-12-24")), ny).date().isoformat() == "2026-12-28"


def test_a_complete_week_asks_for_no_hourly_bars(monkeypatch):
    week, asked = pd.bdate_range("2026-12-07", "2026-12-18"), []
    full = pd.DataFrame(1.0, week, ["Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"])
    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=lambda syms, **kw: asked.append(kw.get("interval")) or pd.concat({"SPY": full}, axis=1)))
    assert len(sb.yahoo(["SPY"], week[0])["SPY"]) == len(week) and asked == [None]


def test_a_missed_decision_is_told_from_one_made_in_time():
    b = book({"A.JK": FLAT}, {})
    L = run(b, at("2026-12-15", 10))                              # an hour after the open: too late for the 14th
    assert sb.missed(b, L)
    sb.advance(b, L, at("2026-12-15", 19))
    assert L["late"] == 1 and not sb.missed(b, L)                 # it was late once; the last decision is on time

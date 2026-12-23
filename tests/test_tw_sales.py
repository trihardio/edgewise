"""The Taiwan sales books pick the reviewer's names at the reviewer's weights, earn his month, and never act on half a file."""

from __future__ import annotations

import copy
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import tw_sales as tw

FIX = Path(__file__).parent / "fixtures/round20/tw_sales.npz"  # made by scripts/research/round20/wire_tw_sales.py from the reviewer's rebuild
MONTHS = ["2026-05", "2026-07", "2026-08", "2026-10", "2026-12"]
NONE = np.iinfo("int32").min


@pytest.fixture(scope="module")
def lab():
    with np.load(FIX) as z:
        return dict(z)


@pytest.fixture(scope="module")
def sold(lab):
    """The sales the live module reads, and seven months before them for the older test months."""
    old = [pd.DataFrame(lab[k].astype(float), pd.PeriodIndex(lab["old_months"], freq="M"), lab["old_codes"]).replace(float(NONE), np.nan)
           for k in ("old_rev", "old_py")]
    return [pd.concat([a, b]) for a, b in zip(old, tw.seed(), strict=True)]


def moved(lab, k):
    return pd.DataFrame({c: lab[f"{k}_moved_{c}"] for c in ("date", "code", "kind", "prev", "ref")})


def inputs(lab, board, month):
    k = f"{board}_{month}"
    now = pd.DataFrame({c: lab[f"{k}_{c}"] for c in ("close", "value", "pe")}, lab[f"{board}_codes"])
    fill = pd.DataFrame({"open": lab[f"{k}_open"], "close": lab[f"{k}_end"], "ref": lab[f"{k}_ref"], "other": lab[f"{k}_other"],
                         "name": lab[f"{board}_codes"]}, lab[f"{board}_codes"])
    resets = moved(lab, k)
    return now, pd.Series(lab[f"{k}_back"], now.index), resets[resets["date"] <= lab[f"{k}_days"][0]], fill


def ranked(lab, sold, board, month, kind="mix"):
    now, back, resets, _ = inputs(lab, board, month)
    window = pd.period_range(pd.Period(month) - 25, pd.Period(month) - 1, freq="M")
    s = tw.score(kind, now, back, resets, tuple(t.loc[window] for t in sold))
    return tw.ranking(s.drop([c for c in tw.config()["late_filers"] if c in s.index]))


def trader(lab, board, month):
    now, _, _, fill = inputs(lab, board, month)

    def able(c):
        q, other = fill.loc[c], pd.Series({"open": fill.at[c, "other"], "close": np.nan})
        return tw.can_trade(q if q["open"] > 0 else None, other, now.at[c, "close"])
    return able


@pytest.mark.parametrize("board", ["main", "tpex"])
@pytest.mark.parametrize("month", MONTHS)
def test_the_reviewers_names_and_weights(lab, sold, board, month):
    best, able = ranked(lab, sold, board, month), trader(lab, board, month)
    for names, keep in ((10, 4), (20, 4), (40, 2)):
        k = f"{board}_{month}_{names}_{keep}"
        held = dict(zip(lab[f"{k}_held"], lab[f"{k}_was"], strict=True))
        goal = tw.targets(best[:names * keep], held, names, keep, lambda c: able(c)[0], lambda c: able(c)[1])
        want = dict(zip(lab[f"{k}_names"], lab[f"{k}_weights"], strict=True))
        assert set(goal) == set(want)
        assert goal == pytest.approx(want, abs=1e-12)


def test_the_choices_of_2026_and_2027_are_the_reviewers():
    assert [tw.choice("main", y) for y in (2026, 2027)] == [("mix", 10, 4), ("mix", 10, 4)]
    assert [tw.choice("tpex", y) for y in (2026, 2027, 2030)] == [("mix", 40, 2), ("mix", 20, 4), ("mix", 20, 4)]


@pytest.mark.parametrize(("book", "board"), [(tw.MAIN, "main"), (tw.SECOND, "tpex")])
def test_an_account_earns_the_reviewers_month(lab, sold, book, board):
    """Bought on 14 July 2026, valued at the open of 12 August: costs, the dividend season and its tax included."""
    L = copy.deepcopy(tw.BLANK) | {"cash": 3e6, "equity": 3e6, "peak": 3e6}
    now, _, _, fill = inputs(lab, board, "2026-07")
    none = pd.DataFrame(columns=fill.columns)
    top = ranked(lab, sold, board, "2026-07")[:40]
    L["plan"] = {"rank": top, "names": 10, "keep": 4, "unread": [], "close": now["close"].to_dict()}
    tw.trade(book, L, fill, none, "2026-07-14")
    assert {s.split(".")[0] for s in L["positions"]} == set(lab[f"{board}_2026-07_new_names"])
    assert all(s.endswith(tw.SUFFIX[board]) for s in L["positions"])
    later = moved(lab, f"{board}_2026-08")
    paid = 0
    for d in sorted(later["date"][later["date"] > pd.Timestamp("2026-07-14")].unique()):
        bars = tw.bars(L, none, none, later, pd.Timestamp(d))
        paid += len(bars)
        sb.play(book, L, bars, str(d)[:10])
    assert paid > 1  # dividends of held names in those weeks
    last = inputs(lab, board, "2026-08")[3]["open"]
    worth = L["cash"] + sum(p["qty"] * last[s.split(".")[0]] for s, p in L["positions"].items())
    assert worth / 3e6 - 1 == pytest.approx(lab[f"{board}_2026-07_new_return"][0], abs=0.003)


@pytest.fixture
def exchange(monkeypatch, tmp_path, lab):
    """The two boards as they were on 11 and 14 December 2026, without a network."""
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")
    monkeypatch.setattr(tw, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    bot._write("settings.json", {"running": True})

    def quotes(board, day):
        now, back, _, fill = inputs(lab, board, "2026-12")
        if day == pd.Timestamp("2026-12-11"):
            x = now.assign(open=np.nan, ref=np.nan)
        elif day.month == 6:
            x = pd.DataFrame({"close": back, "open": np.nan, "ref": np.nan})
        else:
            x = fill.drop(columns="other")
        return x.assign(high=x["close"], low=x["close"], volume=1.0, name=x.index)

    def no_network(url):
        raise AssertionError(url)
    monkeypatch.setattr(tw, "_get", no_network)
    monkeypatch.setattr(tw, "quotes", quotes)
    monkeypatch.setattr(tw, "sessions", lambda first, last: pd.bdate_range(first.replace(day=1), last + pd.offsets.MonthEnd(0)))
    monkeypatch.setattr(tw, "resets", lambda first, last: (x := pd.concat([moved(lab, f"{b}_2026-12") for b in ("main", "tpex")]).drop_duplicates(
        ["date", "code", "kind"]))[(x["date"] >= first) & (x["date"] <= last)])
    return monkeypatch


def at(s):
    return datetime.fromisoformat(s).replace(tzinfo=tw.TAIPEI).timestamp()


def test_tick_waits_for_the_11th_then_buys_the_reviewers_december(exchange, lab):
    tw.tick(at("2026-12-10T18:00"))
    assert [s["state"] for s in tw.status()] == ["waiting", "waiting"]
    tw.tick(at("2026-12-11T18:00"))
    assert [len(s["orders"]) for s in tw.status()] == [10, 40]
    tw.tick(at("2026-12-14T18:00"))
    main, tpex = tw.status()
    for s, board in ((main, "main"), (tpex, "tpex")):
        assert (s["error"], s["currency"], s["venue"], s["orders"]) == (None, "TWD", "tw", [])
        assert {p["symbol"].split(".")[0] for p in s["positions"]} == set(lab[f"{board}_2026-12_new_names"])
        spent = sum(p["paid"] / (1 + tw.FEE) for p in s["positions"])
        cost = 1 - (sum(p["qty"] * (p["open"]) for p in s["positions"]) + bot._read(f"tw_sales_{board}.json", {})["cash"]) / 3e6
        assert cost == pytest.approx(-lab[f"{board}_2026-12_new_return"][0], abs=4e-4)  # the reviewer's costs, and here also TWD 80 an order
        assert spent < 3e6
    assert len(tpex["positions"]) == 39  # one of the 40 opened limit-up: its place stays in cash

    held = [bot._read(b.file, {}) for b in tw.BOOKS]

    def empty(board, day):
        raise RuntimeError("the file is not complete yet")
    exchange.setattr(tw, "quotes", empty)
    tw.tick(at("2026-12-15T18:00"))
    for b, before in zip(tw.BOOKS, held, strict=True):
        after = bot._read(b.file, {})
        assert "not complete" in after["error"]
        assert after["next_try"] > at("2026-12-15T18:00")
        assert (after["positions"], after["cash"], after["checked"]) == (before["positions"], before["cash"], before["checked"])


def test_a_start_in_mid_month_waits_in_cash_and_a_missed_evening_is_made_up(exchange):
    tw.tick(at("2026-12-24T18:00"))
    assert [(s["state"], s["orders"]) for s in tw.status()] == [("waiting", []), ("waiting", [])]
    assert bot._read(tw.MAIN.file, {})["month"] == "2026-12"
    for b in tw.BOOKS:
        (bot.DIR / b.file).unlink()
    tw.tick(at("2026-12-10T18:00"))
    tw.tick(at("2026-12-14T09:01"))  # awake one minute after the open: too late for this one
    assert [(s["late"], s["orders"]) for s in tw.status()] == [(1, []), (1, [])]
    tw.tick(at("2026-12-14T18:00"))
    plan = bot._read(tw.MAIN.file, {})["plan"]
    assert (plan["signal"], len(plan["rank"])) == ("2026-12-11", 40)  # still judged at the first close after the 11th


def test_a_halt_waits_a_stock_long_gone_is_written_off_and_a_stopped_book_sells(exchange):
    none = tw.resets(pd.Timestamp("2027-01-01"), pd.Timestamp("2027-01-02"))
    hold = lambda seen: {"qty": 10.0, "paid": 1000.0, "got": 0.0, "day": seen, "stop": None, "entry": 100.0, "price": 100.0, "open": 100.0, "seen": seen}
    L = copy.deepcopy(tw.BLANK) | {"cash": 0.0, "equity": 3000.0, "peak": 3000.0, "positions": {
        "9998.TW": hold("2026-06-01"), "9999.TW": hold("2026-04-01"), "1101.TW": hold("2026-12-11")}}
    L["positions"]["1101.TW"]["price"] = float(tw.quotes("main", pd.Timestamp("2026-12-11")).at["1101", "close"])
    tw.play(tw.MAIN, L, "main", none, pd.Timestamp("2026-12-14"))
    assert set(L["positions"]) == {"9998.TW", "1101.TW"}
    assert L["cash"] == pytest.approx(10 * 70 * (1 - tw.FEE - tw.TAX))  # 30% lost, as tested
    L["killed"] = "2026-12-11"
    tw.play(tw.MAIN, L, "main", none, pd.Timestamp("2026-12-14"))
    assert set(L["positions"]) == {"9998.TW"}  # nobody can sell a halted stock
    assert L["trades"][-1]["why"] == "stop rule"


def test_places_of_stocks_that_cannot_trade():
    yes = lambda c: True
    top = list("ABCDEFGH")
    assert tw.targets(top, {}, 2, 2, lambda c: c != "A", yes) == {"B": 0.5}  # limit-up: no third choice
    assert tw.targets(top, {"D": 0.6, "Z": 0.4}, 2, 2, yes, yes) == {"D": 0.5, "A": 0.5}  # D is among the first four and stays
    assert tw.targets(top, {"D": 0.6, "Z": 0.3}, 2, 2, yes, lambda c: c != "Z") == {"D": 0.5, "Z": 0.3}  # Z is halted: held, and it keeps its place
    assert tw.targets(top, {"A": 0.3, "Z": 0.7}, 2, 2, yes, lambda c: c != "Z") == pytest.approx({"A": 0.3, "Z": 0.7})  # no money for more A
    assert tw.targets([], {"A": 0.5, "B": 0.5}, 1, 1, yes, lambda c: c == "A") == {"B": 0.5}  # the stop rule sells what it can


def test_limits_halts_and_resets():
    q = lambda o, ref: pd.Series({"open": o, "close": o, "ref": ref})
    assert tw.can_trade(q(110.0, 100.0), None, 100.0) == (False, True)
    assert tw.can_trade(q(90.0, np.nan), None, 100.0) == (True, False)  # no reference price on an ex-date: the last close
    assert tw.can_trade(q(54.9, 49.95), None, 1.0) == (False, True)     # 54.945 rounded down to the tick
    assert tw.can_trade(None, None, 100.0) == (False, False)
    assert tw.can_trade(None, q(50.0, 50.0), 100.0) == (False, True)    # moved to the other board
    day = pd.Timestamp("2026-08-03")
    L = {"positions": {s: {"price": 100.0, "seen": "2026-07-01"} for s in ("1111.TW", "2222.TW", "3333.TW", "4444.TWO")}}
    board = pd.DataFrame({"open": [95.0, 50.0], "high": 96.0, "low": 49.0, "close": [95.0, 50.0], "volume": 1.0, "ref": [np.nan, 50.0]}, ["1111", "3333"])
    resets = pd.DataFrame({"date": [day, day], "code": ["1111", "2222"], "kind": ["div", "cut"], "prev": [100.0, 100.0], "ref": [95.0, 200.0]})
    got = tw.bars(L, board, board.iloc[:0], resets, day)
    assert (got["1111.TW"]["div"], got["1111.TW"]["split"]) == (5.0, 0.0)
    assert (got["2222.TW"]["split"], got["2222.TW"]["close"]) == (0.5, 200.0)  # not traded, but its shares were halved
    assert got["3333.TW"]["split"] == 2.0  # in no list: the exchange's own reference price says it
    assert "4444.TWO" not in got  # halted: it waits at its last price
    assert L["positions"]["4444.TWO"]["seen"] == "2026-07-01"
    with pytest.raises(RuntimeError, match="reset"):
        tw.bars(L, board.assign(ref=np.nan), board.iloc[:0], resets.iloc[:0], day)


def test_half_a_sales_file_is_no_file(monkeypatch, tmp_path):
    """December's figures: too early, too few, then complete. November is corrected by the column for the month before."""
    monkeypatch.setattr(tw, "CACHE", tmp_path)
    rev = tw.seed()[0]
    month, final = pd.Period("2026-12", "M"), pd.Timestamp("2027-01-11")
    names = rev.columns[rev.loc[month - 1].notna()]
    x = pd.DataFrame({"rev": 5.0, "last": 7.0, "py": 4.0}, names)
    monkeypatch.setattr(tw, "published", lambda: (pd.Timestamp("2027-01-10"), month, x))
    with pytest.raises(RuntimeError, match="not final"):
        tw.sales(month, final)
    monkeypatch.setattr(tw, "published", lambda: (final, month, x.iloc[: len(x) * 9 // 10]))
    with pytest.raises(RuntimeError, match="only 90%"):
        tw.sales(month, final)
    assert not list(tmp_path.iterdir())
    monkeypatch.setattr(tw, "published", lambda: (final, month, x))
    now, before = tw.sales(month, final)
    assert (len(now), now.at[month, "2330"], before.at[month, "2330"], now.at[month - 1, "2330"]) == (25, 5.0, 4.0, 7.0)
    monkeypatch.setattr(tw, "published", lambda: pytest.fail("the second account reads the saved file"))
    assert tw.sales(month, final)[0].equals(now)
    with pytest.raises(RuntimeError, match="2027-01"):  # January was never read, and February's file cannot bring back its growth
        monkeypatch.setattr(tw, "published", lambda: (pd.Timestamp("2027-04-11"), month + 3, x))
        tw.sales(month + 3, pd.Timestamp("2027-04-11"))


def test_reads_the_exchanges_own_files(monkeypatch):
    main = {"date": "20261214", "tables": [{}, {"fields": ["證券代號", "證券名稱", "成交股數", "成交筆數", "成交金額", "開盤價", "最高價", "最低價", "收盤價",
                                                           "漲跌(+/-)", "漲跌價差", "最後揭示買價", "最後揭示買量", "最後揭示賣價", "最後揭示賣量", "本益比"],
            "data": [["2330", "台積電", "26,016,548", "1", "54,299,620,135", "2,125.00", "2,135.00", "2,060.00", "2,065.00", "<p style= color:green>-</p>", "80.00", "", "", "", "", "21.02"],
                     ["2002", "中鋼", "1", "1", "2", "20.00", "20.00", "20.00", "20.00", "<p>X</p>", "0.00", "", "", "", "", "9"],
                     ["1101", "台泥", "0", "0", "0", "--", "--", "--", "--", "<p> </p>", "0.00", "", "", "", "", "9"],
                     ["0050", "ETF", "1", "1", "2", "20.00", "20.00", "20.00", "20.00", "<p>+</p>", "0.10", "", "", "", "", "0"]]}]}
    tpex = {"tables": [{"date": "115/12/14", "fields": ["代號", "名稱", "收盤 ", "漲跌", "開盤 ", "最高 ", "最低", "成交股數  ", " 成交金額(元)", " 成交筆數 "],
                        "data": [["8069", "元太", "143.00", "-5.00", "145.50", "146.00", "141.00", "10,792,000", "1,549,713,500", "4,849"]]}]}
    monkeypatch.setattr(tw, "LEAST", {"main": (3, 0.6), "tpex": (1, 1.0)})
    answer = {"MI_INDEX": main, "/otc": tpex}
    monkeypatch.setattr(tw, "_get", lambda url: SimpleNamespace(json=lambda: next(v for k, v in answer.items() if k in url)))
    tw.quotes.cache_clear()
    x = tw.quotes("main", pd.Timestamp("2026-12-14"))
    assert list(x.index) == ["1101", "2002", "2330"]
    assert (x.at["2330", "ref"], x.at["2330", "value"], x.at["2330", "pe"]) == (2145.0, 54_299_620_135.0, 21.02)
    assert x.loc[["2002", "1101"], "ref"].isna().all()
    assert tw.quotes("tpex", pd.Timestamp("2026-12-14")).at["8069", "ref"] == 148.0
    for board in ("main", "tpex"):
        with pytest.raises(RuntimeError, match="not complete"):  # the file of another day
            tw.quotes(board, pd.Timestamp("2026-12-15"))
    tw.quotes.cache_clear()
    assert tw.roc("115年12月01日") == tw.roc("115/12/01") == tw.roc("1151201") == pd.Timestamp("2026-12-01")


def test_when_the_mac_must_be_awake_in_january():
    """The signal is Monday 11 January 2027; orders must be made before Tuesday 09:00 in Taipei. New Year's holidays are known."""
    assert tw.due_day(tw.MAIN, at("2027-01-11T16:59")) == pd.Timestamp("2027-01-08")
    assert tw.due_day(tw.MAIN, at("2027-01-11T17:00")) == pd.Timestamp("2027-01-11")
    assert tw.next_open(pd.Timestamp("2027-01-11")) == at("2027-01-12T09:00")
    assert tw.next_open(pd.Timestamp("2027-02-01")) == at("2027-02-11T09:00")
    assert tw.due_day(tw.MAIN, at("2027-02-09T18:00")) == pd.Timestamp("2027-02-01")

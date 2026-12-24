"""Winter Shield and Snapback Shield give the lab's facts, scores, swaps, sizes and weights, borrow only inside the window, and pay for it."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_shield as us

FIX = Path(__file__).parent / "fixtures/round20/us_shield.npz"  # made by scripts/research/round20/wire_us_shield.py with the lab's code
DAYS = ["2026-01-15", "2026-10-15", "2026-12-21"]                # in the window, outside with four warnings on, in the window


@pytest.fixture(scope="module")
def lab():
    with np.load(FIX) as z:
        return dict(z)


def test_same_facts_costs_and_betas_as_the_research(lab):
    """The reviewer's own code ran on these 16 funds. DHY and IGR have Yahoo's broken prices, IAF, MIN, MGF and ACP a share merger."""
    days = pd.DatetimeIndex(lab["days"]).as_unit("ns")
    raw = {k: pd.DataFrame(lab[f"raw_{k}"].astype(float), days, lab["funds"]) for k in ("high", "low", "close", "volume", "div", "nav")}
    whole = [s for s in lab["funds"] if raw["volume"][s].notna().all()]
    raw["volume"] = raw["volume"].astype(dict.fromkeys(whole, "int64"))  # as Yahoo sends it: decimals here hid a fault (24 December 2026)
    assert {"DHY", "IGR"} & set(whole)
    x = us.repair(raw)
    b = us.base(x)
    np.testing.assert_array_equal(b["elig"].iloc[-1], lab["want_ok"])
    assert lab["want_ok"].sum() > 10
    np.testing.assert_allclose(us.facts(x, b)[list(us.model(2026)["facts"])], lab["want_facts"], atol=1e-6)
    np.testing.assert_allclose(b["cost"].iloc[-1], lab["want_cost"], atol=2e-6)
    avg = pd.Series(lab["avg"], days)
    np.testing.assert_allclose(us.betas(b["r"], avg), lab["want_beta"], atol=1e-4)
    on = us.warnings(avg, pd.Series(lab["spy"], days), pd.Series(lab["hyg"], days)).tail(60)
    np.testing.assert_array_equal(on, lab["want_warnings"])
    assert set(on.sum(axis=1)) == {2, 4, 5}


@pytest.mark.parametrize("day", DAYS)
def test_same_forecasts_and_scores_as_the_lab(lab, day):
    f = pd.DataFrame(lab[f"facts_{day}"], columns=us.model(2026)["facts"])
    got = us.forecasts(f, 2026)
    np.testing.assert_allclose(got["lin5"], lab[f"lin5_{day}"], atol=1e-6)
    np.testing.assert_allclose(got["mix"], lab[f"mix_{day}"], atol=3e-6)
    s = us.combine(got, pd.Series(lab[f"gap_{day}"]), pd.Series(lab[f"beta_{day}"]), float(lab[f"warned_{day}"]), us.choice(2026)["tilt"])
    np.testing.assert_allclose(s, lab[f"score_{day}"], atol=1e-6)
    assert not np.allclose(us.forecasts(f, 2027)["mix"], got["mix"], atol=1e-6)  # January's new fit is another file


def evening(day: pd.Timestamp) -> float:
    return (day.tz_localize("America/New_York") + pd.Timedelta(hours=21, minutes=30)).timestamp()


@pytest.fixture
def market(lab, monkeypatch):
    """The lab's winter of 2025-26 as a market: its returns as prices, its scores as the evening's reading. SPY and the bill rate are made up."""
    days = pd.DatetimeIndex(lab["run_days"]).as_unit("ns")
    table = {k: pd.DataFrame(lab[f"run_{k}"].astype(float), days, lab["run_funds"]) for k in ("score", "cost", "ret", "weight")}
    close = 10 * (1 + table["ret"]).cumprod()
    bars = {s: pd.DataFrame({"open": close[s], "high": close[s], "low": close[s], "close": close[s], "volume": 1e6, "div": 0.0, "split": 0.0,
                             "prev": close[s].shift()}) for s in close}
    bars |= {s: pd.DataFrame({"open": v, "high": v, "low": v, "close": v, "volume": 1.0, "div": 0.0, "split": 0.0, "prev": v}, days)
             for s, v in (("SPY", 1.0), ("^IRX", 3.6))}
    monkeypatch.setattr(sb, "yahoo", lambda names, start: {s: bars[s].loc[start:] for s in names})
    monkeypatch.setattr(us, "quote", lambda sym, session, side: {"bid": 9.99, "ask": 10.01})
    monkeypatch.setattr(us, "read", lambda d: {"score": table["score"].loc[d].dropna(), "cost": table["cost"].loc[d], "disc": table["score"].loc[d],
                                               "usual": table["score"].loc[d], "warned": [], "repeated": 0.1})
    return days, table


@pytest.mark.parametrize("book", us.BOOKS, ids=lambda b: b.rule)
def test_the_account_holds_the_labs_weights_all_winter(lab, market, book):
    """From the lab's slots of 1 December 2025: every close to 6 March 2026, over the window's start and end and the new quarter."""
    days, table = market
    w0, ret = table["weight"].iloc[0], lab["run_book"]
    L = copy.deepcopy(us.BLANK) | {"cash": 1e5, "equity": 1e5, "peak": 1e5, "since": 1.0, "last": str(days[0].date()), "seen": str(days[0].date()),
                                   "slots": [[s, float(v)] for s, v in w0[w0 > 0].items()], "returns": list(ret[:160]), "quarter": "2025Q4",
                                   "size": float(lab["run_size"][0])}
    us.decide(book, L, days[0])
    doubled = 0
    for i, day in enumerate(days[1:-1], 1):
        us.advance(book, L, evening(day))
        nxt = days[i + 1]                                                      # a close's weight earns the next day's return
        times = 2.0 if book is us.WINTER and (nxt >= pd.Timestamp("2025-12-15")) and (nxt <= pd.Timestamp("2026-02-15")) else 1.0
        doubled += times > 1
        want = table["weight"].iloc[i] * lab["run_size"][i] * times
        got = pd.Series({s: p["qty"] * p["price"] / L["equity"] for s, p in L["positions"].items()}).reindex(want.index).fillna(0)
        np.testing.assert_allclose(got, want, atol=2.5e-3, err_msg=str(day.date()))  # whole shares, and gaps under 0.1% wait
        assert L["returns"][-1] == pytest.approx(ret[159 + i], abs=2e-7)
    assert doubled == (42 if book is us.WINTER else 0)
    assert len(L["trades"]) > 5 and L["late"] == 0


@pytest.fixture
def desk(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)

    def run(day: pd.Timestamp) -> list[dict]:
        us.tick(evening(day))
        return [json.loads((tmp_path / b.file).read_text(encoding="utf-8")) for b in us.BOOKS]
    return run


def test_a_start_inside_the_window_buys_tonights_best_ten_at_once_and_pays_for_the_loan(lab, market, desk, monkeypatch):
    days, table = market
    i = days.get_loc("2025-12-22")
    w = table["weight"].iloc[i - 1]
    seed = {"day": str(days[i - 1].date()), "size": 0.9, "returns": list(lab["run_book"][i - 1:i + 159]), "hold": w[w > 0].astype(float).to_dict()}
    real = us.config()
    monkeypatch.setattr(us, "config", lambda: real | {"seed": seed})
    winter, snapback = desk(days[i])
    best = set(table["score"].iloc[i].nlargest(10).index)
    size = snapback["size"]
    assert not winter["error"] and {o["sym"] for o in winter["orders"]} == best and all(o["bid"] == 9.99 for o in winter["orders"])
    assert sum(o["to"] for o in winter["orders"]) == pytest.approx(2 * size, abs=1e-3)
    assert sum(o["to"] for o in snapback["orders"]) == pytest.approx(size, abs=1e-3)
    winter, snapback = desk(days[i + 1])
    assert set(winter["positions"]) == best and winter["days"][-1]["invested"] == pytest.approx(2 * size, abs=0.02)
    assert snapback["cash"] > 0 > winter["cash"] and winter["equity"] < 1e5  # the first day only pays the spreads
    loan, held = winter["cash"], {s: p["qty"] for s, p in winter["positions"].items()}
    monkeypatch.setattr(us, "trade", lambda *a: None)
    winter, _ = desk(days[i + 2])
    assert winter["cash"] == pytest.approx(loan * (1 + (0.036 + 0.015) / 252)) and held == {s: p["qty"] for s, p in winter["positions"].items()}
    assert [s["rule"] for s in us.status()] == ["us-winter-shield", "us-snapback-shield"] and us.status()[0]["state"] == "running"


def test_a_night_of_repeated_navs_waits_for_the_morning_and_a_lost_day_takes_the_day_before(monkeypatch):
    days, funds = pd.bdate_range(end="2026-12-23", periods=8), [f"F{i}" for i in range(20)]
    price = pd.DataFrame({"high": 9.0, "low": 9.0, "close": 9.0, "adj close": 9.0, "volume": 1e6, "div": 0.0}, days)
    nav = pd.DataFrame({"close": [10, 10.1, 10.2, 10.3, 10.4, 10.5, np.nan, 10.5]}, days)
    seen = {}
    monkeypatch.setattr(us.ud, "fetch", lambda f, d: (dict.fromkeys(funds, price), dict.fromkeys(funds, nav.dropna())))
    monkeypatch.setattr(sb, "yahoo", lambda names, start: dict.fromkeys(names, price))
    monkeypatch.setattr(us, "score", lambda x, spy, hyg: seen.update(x) or {})
    us.read.cache_clear()
    monkeypatch.setattr(us.time, "time", lambda: pd.Timestamp("2026-12-24 03:00", tz="UTC").timestamp())
    with pytest.raises(RuntimeError, match="100% of the 2026-12-23 NAVs repeat"):
        us.read(days[-1])
    monkeypatch.setattr(us.time, "time", lambda: pd.Timestamp("2026-12-24 14:31", tz="UTC").timestamp())
    assert us.read(days[-1]) == {"repeated": 1.0} and (seen["nav"].iloc[-2] == 10.5).all()
    us.read.cache_clear()


def test_the_window_leaves_with_its_last_session():
    """15 February 2027 is a holiday, so the last doubled day is the 12th: the evening of the 11th plans the sale at the close of the 12th."""
    d = pd.Timestamp
    assert us.in_window(d("2026-12-15")) and us.in_window(d("2027-02-12")) and not us.in_window(d("2027-02-16")) and not us.in_window(d("2026-12-14"))
    assert us.uf.after(us.uf.after(d("2027-02-11"))) == d("2027-02-16")


def test_a_loan_never_grows_past_the_size_and_a_stopped_book_sells(market):
    """Snapback cannot borrow even when nothing can be sold; after a 27% fall everything goes at the next close."""
    _, table = market
    w = table["weight"].iloc[0]
    funds = list(w[w > 0].index)
    bar = {s: pd.Series({"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0, "volume": 1.0, "div": 0.0, "split": 0.0, "prev": 10.0}) for s in funds}
    L = copy.deepcopy(us.BLANK) | {"cash": 1e5, "equity": 1e5, "peak": 1e5}
    us.trade(us.replace(us.SNAPBACK, slip=lambda s, p: 0.0), L, bar, "2025-12-01", dict.fromkeys(funds, 0.1))
    assert 0 <= L["cash"] < 200 and len(L["positions"]) == 10
    dead = {s: b.copy() for s, b in bar.items()}
    for s in funds[:5]:
        dead[s]["volume"] = 0.0                                                  # five cannot be sold
    L["equity"] = 1e5
    us.trade(us.replace(us.SNAPBACK, slip=lambda s, p: 0.0), L, dead | {"NEW": bar[funds[0]]}, "2025-12-02", {"NEW": 1.0})
    assert L["cash"] >= 0 and set(L["positions"]) == {*funds[:5], "NEW"}
    L |= {"slots": [["NEW", 1.0]], "size": 1.0, "returns": [0.01] * 160, "equity": 1e5, "peak": 1e5 / 0.72, "killed": None, "since": 1.0, "orders": []}
    us.play(us.SNAPBACK, L, dead | {"NEW": bar[funds[0]]}, 0.036, "2025-12-03")
    assert L["killed"] == "2025-12-03" and L["positions"]
    us.play(us.SNAPBACK, L, bar | {"NEW": bar[funds[0]]}, 0.036, "2025-12-04")
    assert not L["positions"] and L["cash"] > 0

"""Discount Snapback gives the lab's facts, forecasts, costs and swaps, and refuses an evening without fresh NAVs."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import stock_book as sb
from edgewise.forwardtest import us_discount as ud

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
    monkeypatch.setattr(ud, "panel", lambda p, n: {"C": one, "N": one})
    monkeypatch.setattr(ud, "facts", lambda x, days: {day: f})
    monkeypatch.setattr(ud, "spreads", lambda x: sp)
    monkeypatch.setattr(ud, "quote", lambda s: {"bid": 9.99, "ask": 10.01})
    got = ud.decide(day, copy.deepcopy(sb.BLANK) | {"cash": 1e5, "equity": 1e5})
    assert len(got) == ud.K and {o["buy"] for o in got} == {0.1} and {o["at"] for o in got} == {"close"}
    assert got[0]["ask"] == 10.01 and ud.slip(got[0]["sym"], 10.0) == pytest.approx(5 * got[0]["spread_charged"], abs=1e-4)
    assert len((tmp_path / "quotes.csv").read_text(encoding="utf-8").splitlines()) == ud.K + 1

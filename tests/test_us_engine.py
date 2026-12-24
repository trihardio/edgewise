"""Leveraged Engine A and B give the lab's weights on the lab's own inputs, use no later data, and order what they decided."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import us_engine as ue

FIX = Path(__file__).parent / "fixtures/round19"
LAB = json.loads((FIX / "us_engine_lab_weights.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def data():
    with np.load(FIX / "us_engine_inputs.npz") as z:
        days = pd.DatetimeIndex(z["days"].astype("datetime64[D]")).as_unit("ns")
        f = pd.DataFrame(z["values"].astype(float), days, z["columns"])
    return f[[*ue.U, "BTC"]], f[[f"ibs_{u}" for u in ue.EQ]].rename(columns=lambda c: c[4:]), f["cash"]


@pytest.fixture(scope="module")
def ours(data):
    base = ue.parts(*data)
    return {"a": ue.weights_a(base, data[0]), "b": ue.weights_b(base, data[0])}


@pytest.mark.parametrize("book", ["a", "b"])
def test_same_weights_as_the_lab(ours, book):
    """Inputs are stored as float32, so the lab's float64 weights match to about 1e-5, not to the last digit."""
    for day, want in LAB[book].items():
        assert ours[book].loc[day].to_dict() == pytest.approx(want, abs=1e-4), day


def test_later_days_do_not_change_a_weight(data, ours):
    cut = [x.loc[:"2020-03-16"] for x in data]
    base = ue.parts(*cut)
    for book, w in (("a", ue.weights_a(base, cut[0])), ("b", ue.weights_b(base, cut[0]))):
        pd.testing.assert_series_equal(w.iloc[-1], ours[book].loc["2020-03-16"], check_exact=True)


def test_orders_wait_for_bitcoin_at_the_close():
    w = pd.Series({"TQQQ": 0.3, "SOXL": 0.0, "IBIT": 0.2})
    held = {"positions": {"SOXL": {"weight": 0.1}, "IBIT": {"weight": 0.05}}}
    got = {o["sym"]: (o["at"], o["to"]) for o in ue.orders(w, held)}
    assert got == {"TQQQ": ("open", 0.3), "SOXL": ("open", 0.0), "IBIT": ("close", 0.2), "BIL": ("open", 0.5)}


def test_missing_past_days_stop_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(ue, "CACHE", tmp_path / "h.parquet")
    days = pd.bdate_range("2026-12-01", periods=6)
    f = pd.DataFrame({"adj close": [1.0, 2, 3, 4, 5, 6]}, index=days)
    ue.check({"SPY": f})
    ue.check({"SPY": f * 0.99})                                   # a dividend scales old prices: the same returns
    with pytest.raises(RuntimeError, match="missing"):
        ue.check({"SPY": f.drop(days[2])})


def test_a_lost_bitcoin_day_comes_from_binance_and_never_stops_a(monkeypatch):
    days = pd.date_range("2026-12-20", periods=5)
    day, f = days[3], pd.DataFrame({"adj close": [1.0, 2, 3, 4, 5]}, index=days)
    lost = {"gone": f.drop(day), "empty": f.mask(f == 4)}
    bars = [[int(d.timestamp() * 1000), 0, 0, 0, str(10.0 * i)] for i, d in enumerate(days)]
    for hole in lost.values():
        monkeypatch.setattr(ue.sb, "yahoo", lambda syms, start, hole=hole: {s: hole if s == "BTC-USD" else f for s in syms})
        monkeypatch.setattr(ue, "_daily", lambda sym, limit: bars)
        for session in days[3:]:                                  # the hole is mended on later sessions too
            got = ue.fetch(["SPY", "BTC-USD"], session)["BTC-USD"]["adj close"]
            assert got.tolist() == [1, 2, 3, 30, 5][:len(got)] and got.index[-1] == session
        monkeypatch.setattr(ue, "_daily", lambda sym, limit: [])
        with pytest.raises(RuntimeError, match="no bitcoin price for 2026-12-23"):
            ue.fetch(["SPY", "BTC-USD"], day)
        assert list(ue.fetch(["SPY"], day)) == ["SPY"]


def test_a_fund_without_its_close_waits(monkeypatch):
    f = pd.DataFrame({"adj close": [1.0, np.nan]}, index=pd.date_range("2026-12-22", periods=2))
    monkeypatch.setattr(ue.sb, "yahoo", lambda syms, start: {"SPY": f})
    with pytest.raises(RuntimeError, match="no 2026-12-23 bar for SPY"):
        ue.fetch(["SPY"], f.index[-1])


def test_no_borrowing():
    got = ue.orders(pd.Series({"TQQQ": 0.5, "SOXL": 0.25, "UGL": 0.5}), {"positions": {}})
    assert [o["to"] for o in got] == [0.4, 0.2, 0.4]

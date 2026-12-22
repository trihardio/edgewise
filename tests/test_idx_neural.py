"""The neural Jakarta books: facts, scores and orders equal the lab's on real past sessions (fixtures from round19/ml_idx)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import idx_neural as nn

FX = Path(__file__).parent / "fixtures" / "round19"


@pytest.fixture(scope="module")
def lab() -> pd.DataFrame:
    z = np.load(FX / "idx_neural_facts.npz")
    return pd.DataFrame(z["x"], z["sym"], z["names"]).assign(day=z["day"])


def test_facts_equal_the_labs_build():
    z = np.load(FX / "idx_neural_panel.npz")
    m = {k: pd.DataFrame(z[k].astype(float), z["day"], z["syms"]) for k in "CHLRVD"} | {"X": pd.Series(z["X"], z["day"])}
    want = pd.DataFrame(z["facts"], z["fact_syms"], z["fact_names"])
    got = nn.facts(m, nn.FIXED["sectors"])
    assert set(got.index) == set(want.index) and len(want) == 14
    # half a place among 14 names is a tie in the lab's float32; a whole place is 0.071
    pd.testing.assert_frame_equal(got.loc[want.index, want.columns], want, check_dtype=False, atol=0.036, rtol=0)
    assert np.isclose(got.loc[want.index, want.columns], want, atol=1e-4, equal_nan=True).mean() > 0.99


def test_scores_equal_the_labs(lab):
    for _, day in lab.groupby("day"):
        got, want = nn.score(day), day["score"].dropna()
        assert len(got) == len(want) > 250
        assert np.allclose(got, want[got.index], atol=1e-6)


@pytest.mark.parametrize(("book", "n", "gated"), [("rank", 10, True), ("three", 3, False)])
def test_orders_equal_the_labs_simulator(lab, book, n, gated):
    want = json.loads((FX / "idx_neural_orders.json").read_text(encoding="utf-8"))[book]
    assert len(want) == 4
    for day, w in want.items():
        f = lab[lab["day"] == day]
        got = nn.orders(nn.score(f), f["value20"], float(f["m_br"].iloc[0]), w["held"], n, gated)
        assert sorted(o["sym"] for o in got if "sell" in o) == w["sells"]
        assert sorted(o["sym"] for o in got if "buy" in o) == w["buys"]
        assert all(o["max_value"] == pytest.approx(0.05 * f["value20"][o["sym"]]) for o in got if "buy" in o)


def test_a_shut_gate_stops_buys_but_not_sales():
    ranked = pd.Series(np.linspace(1, 0, 60), [f"S{i}" for i in range(60)])
    value = pd.Series(2e9, ranked.index)
    got = nn.orders(ranked, value, 0.40, ["S39", "S40", "GONE"], 10, gated=True)
    assert [(o["sym"], o["sell"]) for o in got] == [("S40", 1.0), ("GONE", 1.0)]
    assert sum("buy" in o for o in nn.orders(ranked, value, 0.41, ["S39", "S40", "GONE"], 10, gated=True)) == 9
    assert nn.orders(ranked[:19], value, 0.9, ["GONE"], 10, gated=True) == []


def test_the_five_session_calendar_hangs_on_the_anchor():
    days = pd.bdate_range("2026-11-02", "2027-02-26")
    k = days.get_loc(nn.ANCHOR)
    assert [i - k for i in range(k, k + 11) if nn.due(days[:i + 1])] == [0, 5, 10]
    assert nn.due(days[7:k + 6])  # a shorter window does not shift it
    with pytest.raises(RuntimeError):
        nn.due(days[k + 1:])


def test_a_rights_issue_and_a_dividend_are_not_falls():
    days = pd.bdate_range("2026-01-05", periods=3)
    one = lambda *v: pd.DataFrame({"A.JK": v}, days, dtype=float)
    w = {"prev": one(100, 100, 50), "close": one(100, 50, 45), "high": one(100, 50, 45), "low": one(100, 50, 45),
         "volume": one(1, 1, 1)}
    w["prev"].iloc[1] = 50.0  # the exchange halves the reference price; day 3 pays 5 on a close of 45
    p = {"div": one(0, 0, 5), "close": one(100, 50, 45), "index": pd.DataFrame({"close": 1.0}, days)}
    ret = nn.total_return(p, w)["C"]["A.JK"].pct_change()
    assert ret.iloc[1] == pytest.approx(0) and ret.iloc[2] == pytest.approx(-0.1 + 0.9 * 5 / 45)

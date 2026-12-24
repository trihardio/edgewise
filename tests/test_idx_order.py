"""The new order of the IDX swing picks: the lab's own numbers on 46 real stocks (session of 23 December 2026), and what it may never do to
the list. No network."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_idx_vote import exchange  # noqa: F401 - a fixture

from lemma.screener import idx_order as io
from lemma.screener import today

FIX = Path(__file__).parent / "fixtures" / "round22" / "idx_order.npz"
WIDE = ("C", "H", "R", "V", "prev", "net", "val")


@pytest.fixture(scope="module")
def z():
    return np.load(FIX)


@pytest.fixture
def frames(z):
    days, names = pd.DatetimeIndex(z["days"]), list(z["names"])
    return {k: pd.DataFrame(z[k], days, names) for k in WIDE} | {"X": pd.Series(z["X"], days)}


def test_facts_forests_and_order_are_the_labs(z, frames):
    x = io.facts(frames)
    assert list(x.index) == list(z["names"]) and tuple(x.columns) == io.FACTS and x.shape == (46, 24)
    np.testing.assert_allclose(x.to_numpy(float), z["facts"], rtol=1e-5, atol=1e-6)
    four = io.learned(x)
    np.testing.assert_allclose(four.to_numpy(), z["four"], atol=1e-4)
    t = io.rank(pd.Series(z["neural"], x.index).dropna(), pd.Series(z["vote"], x.index), four)
    assert list(t.index) == list(z["order"]) and list(t["grade"]) == list(z["grade"]) and list(t["votes"]) == list(z["votes"])


def test_a_split_is_not_five_times_the_trading(frames):
    """A 1:5 split ten sessions ago: price a fifth, share count five times, the money the same. Every fact must stay."""
    name = frames["R"].iloc[-1].idxmax()  # dear enough to stay over Rp 60 after it
    plain = io.facts(frames)
    p = {k: f.copy() for k, f in frames.items()}
    late = p["R"].index[-10:]
    p["R"].loc[late, name] /= 5
    p["prev"].loc[late, name] /= 5  # the exchange's reference price on the first day is the last close, divided
    p["V"].loc[late, name] *= 5
    split = io.facts(p)
    keep = [k for k in io.FACTS if k != "foreign"]
    np.testing.assert_allclose(split.loc[name, keep].astype(float), plain.loc[name, keep].astype(float), rtol=1e-3)


def test_the_grades_and_their_record():
    names = [f"S{i:02}" for i in range(40)]
    up = pd.Series(range(40), names, dtype=float)
    four = pd.DataFrame({g: up for g in io.GOALS})
    four["up"] = -up
    t = io.rank(up, up * 0, four)  # nobody holds anything: the vote score is empty, not a tie
    assert t.index[0] == "S39" and t.loc["S39", "grade"] == "A" and t.loc["S39", "by"] == ["neural", "rank", "ret", "top"]
    assert t.loc["S00", "votes"] == 1 and t.loc["S00", "grade"] == "C"
    assert t.loc["S20", "grade"] == "D" and t.loc["S05", "grade"] == "F"
    g = io.tested()["grades"]
    assert {k: v["up20_pct"] for k, v in g.items()} == {"A": 53, "B": 51, "C": 44, "D": 39, "F": 35}  # the reviewer's


def _row(symbol, strategy="one", grade="A", day="2026-12-23"):
    return {"symbol": symbol, "strategy": strategy, "spec": strategy, "side": "long", "grade": grade, "score": 80.0, "fired": False,
            "bar_time": int(pd.Timestamp(day, tz="UTC").timestamp())}


MADE = {"session": "2026-12-23", "stocks": 300, "rows": {
    "BBBB": {"place": 2, "grade": "B", "votes": 3, "by": ["neural", "vote", "ret"]}, "CCCC": {"place": 150, "grade": "F", "votes": 0, "by": []}}}


def test_the_list_keeps_every_setup_and_only_moves(monkeypatch):
    monkeypatch.setattr(io, "ranking", lambda session: MADE)
    rows = [_row("IDX:THIN"), _row("IDX:CCCC"), _row("IDX:BBBB", "one", "C"), _row("IDX:BBBB", "two", "D")]
    got, about = io.tag(rows)
    assert [(r["symbol"], r["strategy"]) for r in got] == [("IDX:BBBB", "one"), ("IDX:BBBB", "two"), ("IDX:CCCC", "one"), ("IDX:THIN", "one")]
    assert [{k: v for k, v in r.items() if k != "stock_rank"} for r in sorted(got, key=lambda r: rows.index({k: r[k] for k in rows[0]}))] == rows
    first, last = got[0]["stock_rank"], got[-1]["stock_rank"]
    assert (first["grade"], first["up20_pct"], first["place"], first["of"], first["votes"]) == ("B", 51, 2, 300, 3)
    assert "the Vote Book's voters" in first["why"][0] and "51 times in 100" in first["why"][1]
    assert "lower two fifths" in got[2]["stock_rank"]["why"][0]
    assert last["grade"] is None and "No chance measured" in last["why"][0]
    assert about["day"] == "2026-12-23" and about["error"] is None and "ranking of 23 December)" in about["note"]
    assert io.tag([]) == ([], about | io.tag([])[1])


def test_without_a_ranking_the_old_order_stands_and_says_so(monkeypatch, tmp_path):
    monkeypatch.setattr(io, "SAVED", tmp_path)

    def late(session):
        raise RuntimeError("the exchange's summary is not out yet")

    monkeypatch.setattr(io, "compute", late)
    rows = [_row("IDX:CCCC", day="2026-12-28"), _row("IDX:BBBB", day="2026-12-28")]
    got, about = io.tag(rows)
    assert got == rows and about["day"] is None and "not out yet" in about["error"] and "own order" in about["note"]
    (tmp_path / "2026-12-23.json").write_text(json.dumps(MADE), encoding="utf-8")  # the last one made is five days old: used, and named
    got, about = io.tag(rows)
    assert [r["symbol"] for r in got] == ["IDX:BBBB", "IDX:CCCC"] and "23 December, the last one made" in about["note"] and about["error"]
    assert io.tag([_row("IDX:BBBB", day="2027-01-11")])[1]["day"] is None  # too old


def test_the_today_view_follows_it_and_leaves_other_markets_alone(monkeypatch, tmp_path):
    monkeypatch.setattr(today, "DIR", tmp_path)
    monkeypatch.setattr(io, "ranking", lambda session: MADE)
    rows, _ = io.tag([_row("IDX:THIN"), _row("IDX:CCCC"), _row("IDX:BBBB", grade="D")])
    today.record({"job_id": "x"}, {"market": "idx", "kind": "swing", "rows": rows}, now=1_798_100_000)
    seen = today.summary("idx", "swing", now=1_798_100_000)["rows"]
    assert [r["symbol"] for r in seen] == ["IDX:BBBB", "IDX:CCCC", "IDX:THIN"] and seen[0]["stock_rank"]["up20_pct"] == 51
    assert io.place({"symbol": "BINANCE:BTCUSDT"}) == 0


def test_a_ranking_from_the_apps_feeds_is_made_once(exchange, monkeypatch, tmp_path):  # noqa: F811
    days = exchange[1]
    from lemma.forwardtest import idx_panel

    monkeypatch.setattr(io, "SAVED", tmp_path / "order")
    monkeypatch.setattr(io, "_bars", lambda session: idx_panel.load(session))
    monkeypatch.setattr(io, "_foreign", lambda at: {k: pd.DataFrame(v, at, idx_panel.load(at[-1])["close"].columns) for k, v in (("net", 1e8), ("val", 1e10))})
    made = io.ranking(days[-1])
    assert made["session"] == "2026-12-22" and made["stocks"] == len(made["rows"]) == 40
    assert [r["place"] for r in made["rows"].values()] == list(range(1, 41)) and "AAAX" in made["rows"]
    monkeypatch.setattr(io, "compute", lambda session: pytest.fail("made twice"))
    assert io.ranking(days[-1]) == made

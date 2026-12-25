"""Neural Three, average of six versions: its targets are the reviewer's (real sessions, 12 January to 13 February 2026), orders stop at
the edge of the band, and a whole evening runs on a made-up exchange. No network, no real ledger."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_idx_vote import _evening, exchange  # noqa: F401 - exchange is a fixture

from lemma.forwardtest import idx_neural_six as six
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import stock_book as sb

FIX = Path(__file__).parent / "fixtures" / "round23" / "idx_neural_six.npz"


def test_45_books_make_the_reviewers_targets():
    z = np.load(FIX)
    D = {k: z[k].astype(float) for k in ("O", "C", "F", "adj", "value")} | {"names": list(z["names"])}
    D |= {"L": D["C"], "gate": [np.ones(len(D["C"]), bool)]}
    D, since = six.flat(D), int(z["since"])
    books, bought = iv.unpack(json.loads(str(z["start"])), D, 0), 0
    gaps = []
    best = [[[int(j) for j in row]] * 2 for row in z["order"]]
    assert set(books) == set(six.WEIGHT) and len(books) == 45 and sum(six.WEIGHT.values()) == pytest.approx(1)
    for t in range(len(D["C"])):
        if t:
            before = {k: set(b["held"]) for k, b in books.items()}
            six.advance(books, D, t, since + t, {"tick": z["tk"][t], "nobuy": z["nobuy"][t], "nosell": z["nosell"][t]}, best[t - 1])
            bought += sum(len(set(b["held"]) - before[k]) for k, b in books.items())
        got = six.target(books, D, t, since + t, best[t])
        gap = np.array([got.get(n, 0.0) for n in D["names"]]) - np.minimum(z["want"][t], six.MOST)
        # he fixes the money of a planned buy at the close, `idx_vote.step` at the open. The last buy of a full book gets the leftover
        # cash, so one of the two may own a crumb that keeps a slot shut while the other refills it: a few of the 45 books differ
        gaps.append(gap)
    assert bought > 50
    want = np.minimum(z["want"], six.MOST)
    assert np.abs(gaps).max() < 0.05 and np.abs(gaps).sum(1).mean() < 0.05
    assert np.corrcoef((want + gaps).ravel(), want.ravel())[0, 1] > 0.995


def test_a_ten_session_book_looks_every_tenth_session():
    assert [d for d in range(-12, 25) if six.looks("4|10@3", d)] == [-7, 3, 13, 23]
    assert [d for d in range(12) if six.looks("3|5@4", d)] == [4, 9]


def _ledger(**weights: float) -> dict:
    held = {s: {"qty": 1000.0, "price": 1e5 * w, "paid": 1e8 * w, "got": 0.0, "day": "2026-12-01", "stop": None, "open": 1.0,
                "entry": 1e5 * w} for s, w in weights.items()}
    worth = sum(p["qty"] * p["price"] for p in held.values())
    return copy.deepcopy(sb.BLANK) | {"equity": 1e8, "cash": 1e8 - worth, "peak": 1e8, "positions": held}


def test_orders_trade_to_the_edge_of_the_band():
    L = _ledger(GONE=0.02, NEAR=0.10, FAT=0.20, THIN=0.10, STUCK=0.10)
    L["orders"] = [{"sym": "STUCK", "sell": 1.0, "at": "open", "waits": True}]
    want = {"NEAR": 0.135, "FAT": 0.15, "THIN": 0.25, "STUCK": 0.09, "NEW": 0.05, "SMALL": 0.039}
    got = {o["sym"]: o for o in six.orders(want, dict.fromkeys(want, 1e9), L)}
    assert list(got) == ["GONE", "FAT", "THIN", "NEW", "STUCK"]
    assert got["GONE"]["sell"] == 1.0 and got["FAT"]["to"] == pytest.approx(0.19) and got["STUCK"]["buy"] == 0.0
    assert got["THIN"]["buy"] == pytest.approx(0.11) and got["NEW"]["buy"] == pytest.approx(0.05) and got["NEW"]["max_value"] == 5e7


def test_an_open_past_the_edge_never_trades_the_other_way(monkeypatch):
    monkeypatch.setattr(sb, "_locked", lambda *a: False)
    L = _ledger(FAT=0.20, THIN=0.10)
    L["orders"] = six.orders({"FAT": 0.15, "THIN": 0.15}, {"FAT": 1e9, "THIN": 1e9}, L)
    bar = lambda close, open_: pd.Series({"open": open_, "close": open_, "prev": close, "volume": 1.0})
    sb._fill(six.BOOK, L, {"FAT": bar(20000.0, 17000.0), "THIN": bar(10000.0, 12500.0)}, "open", "2026-12-28")
    assert L["positions"]["FAT"]["qty"] == 1000 and L["positions"]["THIN"]["qty"] >= 1000 and not L["orders"]


def test_the_config_starts_every_book_with_holdings():
    F = six.FIXED
    assert set(F["books"]) == set(six.WEIGHT) and all(b["held"] for b in F["books"].values())
    assert all(b["cash"] + sum(h[0] for h in b["held"].values()) == pytest.approx(1, abs=1e-6) for b in F["books"].values())
    # they must stand on the ranking that trades: the tested table's own holdings kept a third outside its best 12, to be sold again soon
    inside = sum(six.WEIGHT[k] * h[0] for k, b in F["books"].items() for n, h in b["held"].items() if n in F["best"][:12])
    assert inside > 0.8


def test_a_whole_evening_then_the_next(exchange, monkeypatch):  # noqa: F811
    seen, days, folder = exchange
    monkeypatch.setattr(six, "STATE", folder / "six" / "state.json")
    monkeypatch.setattr(six, "FIXED", {"day": "2026-12-08", "books": {k: {"cash": 1.0, "held": {}} for k in six.WEIGHT}})
    ledger = lambda: json.loads((folder / six.BOOK.file).read_text(encoding="utf-8"))
    seen["end"] = days[-2]
    monkeypatch.setattr(sb.time, "time", lambda: _evening(seen["end"]))
    six.tick(_evening(days[-2]))
    first = ledger()
    assert first["error"] is None and first["orders"]
    assert all(six.BAND < o["buy"] <= six.MOST and o["max_value"] > 0 for o in first["orders"])
    seen["end"] = days[-1]
    six.tick(_evening(days[-1]))
    L = ledger()
    assert L["error"] is None and set(L["positions"]) == {o["sym"] for o in first["orders"]}
    kept = json.loads(six.STATE.read_text(encoding="utf-8"))
    assert kept["day"] == str(days[-1].date()) and all(b["held"] for b in kept["books"].values())
    six.STATE.unlink()                                                      # a lost file is played again from the seed
    six.decide(days[-1], L)
    again = json.loads(six.STATE.read_text(encoding="utf-8"))
    for k, b in kept["books"].items():
        assert b["held"].keys() == again["books"][k]["held"].keys()
        assert b["cash"] == pytest.approx(again["books"][k]["cash"], abs=1e-9)
    s = six.status()
    assert s["rule"] == "idx-neural-six" and s["halt_pct"] == 40 and s["tier"] == "MOONSHOT" and s["venue"] == "idx" and s["positions"]

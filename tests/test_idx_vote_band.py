"""The Vote Book with the wide band: trades stop at the edge, an open that jumps past it turns no order around, and two evenings run on a
made-up exchange with the voters shared with `idx_vote_early`. No network, no real ledger."""

from __future__ import annotations

import copy
import json

import pandas as pd
import pytest
from test_idx_vote import _evening, exchange  # noqa: F401 - exchange is a fixture

from lemma.forwardtest import idx_vote_band as ib
from lemma.forwardtest import idx_vote_early as ie
from lemma.forwardtest import stock_book as sb


def _ledger(weights: dict[str, float], waits: tuple[str, ...] = ()) -> dict:
    held = {s: {"qty": 1e5 * w, "price": 1000.0, "paid": 1e8 * w, "got": 0.0, "entry": 1000.0, "day": "2026-12-22", "stop": None}
            for s, w in weights.items()}
    return copy.deepcopy(sb.BLANK) | {"equity": 1e8, "peak": 1e8, "cash": 1e8 * (1 - sum(weights.values())), "positions": held,
                                      "orders": [{"sym": s, "sell": 1.0, "at": "open", "waits": True} for s in waits]}


def _orders(want: dict[str, float], L: dict) -> list[dict]:
    return ib.to_edge(ie.orders(want, dict.fromkeys(want, 1e12), L, 0.01), L)


def test_trades_stop_at_the_edge():
    L = _ledger({"GONE": 0.04, "NEAR": 0.05, "FAT": 0.09, "THIN": 0.03, "STUCK": 0.05, "TOP": 0.124}, waits=("STUCK",))
    want = {"NEAR": 0.074, "FAT": 0.06, "THIN": 0.08, "STUCK": 0.04, "NEW": 0.03, "SMALL": 0.024, "TOP": 0.2}
    got = _orders(want, L)
    assert [(o["sym"], o.get("sell"), o.get("to"), o.get("buy")) for o in got] == [
        ("GONE", 1.0, None, None), ("FAT", None, 0.085, None), ("NEW", None, 0.03, None), ("THIN", None, None, 0.025),
        ("STUCK", None, None, 0.0)]


@pytest.mark.parametrize("fat, thin", [(1000, 1000), (800, 1000), (1000, 2500), (1200, 700)])
def test_an_open_past_the_edge_turns_no_order_around(fat, thin):
    L = _ledger({"FAT": 0.09, "THIN": 0.03, "STUCK": 0.05}, waits=("STUCK",))
    L["orders"] = _orders({"FAT": 0.06, "THIN": 0.08, "STUCK": 0.04}, L)
    before = {s: p["qty"] for s, p in L["positions"].items()}
    bars = {s: pd.Series({"open": x, "high": x * 1.01, "low": x * 0.99, "close": x, "volume": 1e9, "prev": x})
            for s, x in {"FAT": float(fat), "THIN": float(thin), "STUCK": 1000.0}.items()}
    sb.play(ib.BOOK, L, bars, "2026-12-23")
    after = {s: p["qty"] for s, p in L["positions"].items()}
    assert after["FAT"] <= before["FAT"] and after["THIN"] > before["THIN"] and after["STUCK"] == before["STUCK"] and not L["orders"]
    if fat == thin:
        assert L["positions"]["FAT"]["weight"] == pytest.approx(0.085, abs=1.1e-3)
        assert L["positions"]["THIN"]["weight"] == pytest.approx(0.055, abs=1.1e-3)  # a lot is 0.1% of the account
    if fat == 800:
        assert after["FAT"] == before["FAT"]  # the open already did the trim


def test_two_evenings_share_the_voters(exchange, monkeypatch):  # noqa: F811
    seen, days, folder = exchange
    keys = ["L|0.85|0|5|0|5|4", *(f"N|0|5|2|0@{d}" for d in range(5))]
    seed = {"day": "2026-12-18", "books": {k: {"cash": 1.0, "held": {}} for k in keys}}
    monkeypatch.setattr(ie, "STATE", folder / "early" / "state.json")
    monkeypatch.setattr(ie, "FIXED", {"anchor": "2026-12-18", "seed": seed, "voters": {"2026": keys}, "band": {"2026": 0.01}})
    ledger = lambda b: json.loads((folder / b.BOOK.file).read_text(encoding="utf-8"))
    monkeypatch.setattr(sb.time, "time", lambda: _evening(seen["end"]))
    seen["end"] = days[-2]
    ie.tick(_evening(days[-2]))
    ib.tick(_evening(days[-2]))
    old, new = ledger(ie), ledger(ib)
    assert new["error"] is None and new["orders"] == [o for o in old["orders"] if o["to"] > ib.BAND] != []
    seen["end"] = days[-1]
    ib.tick(_evening(days[-1]))  # this time the new account looks first
    voters = ie.STATE.read_text(encoding="utf-8")
    ie.tick(_evening(days[-1]))
    assert json.loads(voters)["day"] == str(days[-1].date()) and ie.STATE.read_text(encoding="utf-8") == voters
    L = ledger(ib)
    assert L["error"] is None and ledger(ie)["error"] is None and set(L["positions"]) == {o["sym"] for o in new["orders"]}
    s = ib.status()
    assert s["rule"] == "idx-vote-book-band" and s["halt_pct"] == 22 and s["tier"] == "WIN" and s["venue"] == "idx" and s["positions"]

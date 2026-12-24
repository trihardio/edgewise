"""The Vote Book one session sooner: its targets are the reviewer's (real sessions, 12 January to 13 February 2026), a plan is what the
voter then does, and a whole evening runs on a made-up exchange. No network, no real ledger."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_idx_vote import _evening, exchange  # noqa: F401 - exchange is a fixture

from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import idx_vote_early as ie
from lemma.forwardtest import stock_book as sb

FIX = Path(__file__).parent / "fixtures" / "round22" / "idx_vote_early.npz"


def test_the_plans_make_the_reviewers_targets_and_come_true(monkeypatch):
    z = np.load(FIX)
    D = {k: z[k] for k in ("O", "L", "C", "F", "adj", "value", "atr14", "atr22", "ma100", "top22", "rank", "rise5", "lead", "breadth",
                           "gate")} | {"names": list(z["names"])}
    keys, since = json.loads(str(z["voters"])), int(z["since"])
    monkeypatch.setattr(ie, "FIXED", {"voters": {"2026": keys}})
    assert len(keys) == 140 and sum(k[0] == "L" for k in keys) == 40
    books, bought = iv.unpack(json.loads(str(z["start"])), D, 0), 0
    plans: dict = {}
    for t in range(len(D["C"])):
        order = lambda s: [[int(j) for j in row if j > -2] for row in z["order"][s]]  # -1 is a stock the fixture left out
        if t:
            before = {k: set(b["held"]) for k, b in books.items()}
            for k, b in books.items():
                iv.step(ie.rule(k), b, D, t, {"tick": z["tk"][t], "nobuy": z["nobuy"][t], "nosell": z["nosell"][t]},
                        order(t - 1) if ie.looks(k, since + t - 1) else None)
                new, stuck = set(b["held"]) - before[k], (before[k] & set(b["held"])) - set(plans[k])
                assert new <= set(plans[k])  # a voter buys nothing it did not plan, and misses a plan only for a reason
                assert all(j in new or z["nobuy"][t, j] or stuck for j, x in plans[k].items() if x > 0.01 and j not in before[k])
                bought += len(new)
        plans = {k: ie.planned(k, b, D, t, order(t) if ie.looks(k, since + t) else None) for k, b in books.items()}
        got = ie.target({k: {D["names"][j]: x for j, x in p.items()} for k, p in plans.items()}, 2026)
        gap = np.array([got.get(n, 0.0) for n in D["names"]]) - z["want"][t]
        # the reviewer's engine fixes the money of a planned buy at the close, the live voters at the open: single voters drift apart
        assert abs(gap).max() < 0.03 and abs(gap).sum() < 0.11, t
    assert bought > 200


def test_the_neural_voters_look_on_their_own_weekday():
    assert [d for d in range(12) if ie.looks("N|0|3|2|0@4", d)] == [4, 9]
    assert not any(ie.looks("L|0.85|0|5|0|5|4", d) for d in range(5))


def test_orders_wait_for_the_band():
    held = {s: {"qty": 1000.0, "price": 1000.0 * w} for s, w in {"GONE": 4, "NEAR": 5, "FAT": 9, "STUCK": 5}.items()}
    L = {"equity": 1e8, "positions": held, "orders": [{"sym": "STUCK", "to": 0.01, "at": "open", "waits": True}]}
    want = {"NEAR": 0.074, "FAT": 0.06, "STUCK": 0.051, "NEW": 0.03, "SMALL": 0.02, "BIG": 0.25}
    got = ie.orders(want, dict.fromkeys(want, 1e9), L, 0.025)
    assert [(o["sym"], o.get("to", "all")) for o in got] == [("GONE", "all"), ("FAT", 0.06), ("BIG", 0.1), ("NEW", 0.03), ("STUCK", 0.051)]
    assert len(ie.orders(want, dict.fromkeys(want, 1e9), L, 0.01)) == 7


def test_januarys_choice_takes_over_at_the_last_close_of_december():
    assert [ie.next_year(pd.Timestamp(d)) for d in ("2026-12-29", "2026-12-30", "2026-12-31", "2027-01-04")] == [2026, 2027, 2027, 2027]
    assert ie.of_year({"2026": 1, "2027": 2}, 2030) == 2 and ie.of_year({"2026": 1, "2027": 2}, 2025) == 1


def test_the_config_holds_every_voter_of_every_year():
    F = ie.FIXED
    for year, keys in F["voters"].items():
        neural = [k for k in keys if k[0] == "N"]
        assert len(keys) - len(neural) == 40 and len({ie.rule(k) for k in neural}) == 20 and len(neural) == 100
        assert set(keys) <= set(F["seed"]["books"]) and F["band"][year] == iv.BAND == 0.01  # fixed, never chosen
    assert all(b["cash"] + sum(h[0] for h in b["held"].values()) == pytest.approx(1, abs=1e-6) for b in F["seed"]["books"].values())
    assert pd.Timestamp(F["anchor"]) <= pd.Timestamp(F["seed"]["day"])


def test_a_whole_evening_then_the_next(exchange, monkeypatch):  # noqa: F811
    seen, days, folder = exchange
    keys = ["L|0.85|0|5|0|5|4", *(f"N|0|5|2|0@{d}" for d in range(5))]
    seed = {"day": "2026-12-18", "books": {k: {"cash": 1.0, "held": {}} for k in keys}}
    monkeypatch.setattr(ie, "STATE", folder / "early" / "state.json")
    monkeypatch.setattr(ie, "FIXED", {"anchor": "2026-12-18", "seed": seed, "voters": {"2026": keys}, "band": {"2026": 0.01}})
    ledger = lambda: json.loads((folder / ie.BOOK.file).read_text(encoding="utf-8"))
    seen["end"] = days[-2]
    monkeypatch.setattr(sb.time, "time", lambda: _evening(seen["end"]))
    ie.tick(_evening(days[-2]))
    first = ledger()
    assert first["error"] is None and first["orders"]
    assert all(0.01 < o["to"] <= 0.10 and o["max_value"] > 0 for o in first["orders"])
    assert json.loads(ie.STATE.read_text(encoding="utf-8"))["day"] == str(days[-2].date())
    assert not iv.STATE.exists()  # the old book's voters are not touched
    seen["end"] = days[-1]
    ie.tick(_evening(days[-1]))
    L = ledger()
    assert L["error"] is None and set(L["positions"]) == {o["sym"] for o in first["orders"]}
    assert all(p["qty"] % 100 == 0 for p in L["positions"].values())
    kept = json.loads(ie.STATE.read_text(encoding="utf-8"))
    ie.STATE.unlink()                                                       # a lost file is played again from the seed
    ie.decide(days[-1], L)
    again = json.loads(ie.STATE.read_text(encoding="utf-8"))
    for k, b in kept["books"].items():
        assert b["held"].keys() == again["books"][k]["held"].keys()
        assert b["cash"] == pytest.approx(again["books"][k]["cash"], abs=1e-9)
    s = ie.status()
    assert s["rule"] == "idx-vote-early" and s["halt_pct"] == 21 and s["tier"] == "WIN" and s["venue"] == "idx" and s["positions"]

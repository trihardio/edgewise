"""The IDX Vote Book makes the reviewer's targets (real sessions, 12 January to 13 February 2026, through the worst fall), and a whole
evening runs on a made-up exchange. No network, no real ledger."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot, idx_panel
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import stock_book as sb

FIX = Path(__file__).parent / "fixtures" / "round20" / "idx_vote.npz"


def test_sixty_voters_make_the_reviewers_targets(monkeypatch):
    z = np.load(FIX)
    D = {k: z[k] for k in ("O", "L", "C", "F", "adj", "value", "atr14", "atr22", "ma100", "top22", "rank", "rise5", "lead", "breadth",
                           "gate")} | {"names": list(z["names"])}
    keys = json.loads(str(z["voters"]))
    monkeypatch.setattr(iv, "FIXED", {"voters": {"2026": keys}})
    assert len(keys) == 60 and sum(k[0] == "L" for k in keys) == 40
    books, traded = iv.unpack(json.loads(str(z["start"])), D, 0), 0
    for t in range(1, len(D["C"])):
        order = [[int(j) for j in row if j > -2] for row in z["order"][t - 1]]  # -1 is a stock the fixture left out
        before = {k: set(b["held"]) for k, b in books.items()}
        for k, b in books.items():
            iv.step(k, b, D, t, {"tick": z["tk"][t], "nobuy": z["nobuy"][t], "nosell": z["nosell"][t]}, order if order[0] else None)
        traded += sum(len(before[k] ^ set(b["held"])) for k, b in books.items())
        got = iv.target(iv.pack(books, D, t), 2026)
        want = {n: float(w) for n, w in zip(D["names"], z["want"][t], strict=True) if w > 0}
        assert got.keys() == want.keys()
        assert max(abs(got[n] - want[n]) for n in want) < 2e-4
    assert traded > 300 and len(z["want"]) > 20


def test_orders_wait_for_a_one_percent_gap_and_replace_a_stuck_sale():
    held = {s: {"qty": 1000.0, "price": 1000.0 * w} for s, w in {"GONE": 4, "NEAR": 5, "FAT": 9, "STUCK": 5}.items()}
    L = {"equity": 1e8, "positions": held, "orders": [{"sym": "STUCK", "to": 0.01, "at": "open", "waits": True}]}
    want = {"NEAR": 0.059, "FAT": 0.07, "STUCK": 0.051, "NEW": 0.03, "BIG": 0.25}
    got = iv.orders(want, dict.fromkeys(want, 1e9), L)
    assert [(o["sym"], o.get("to", "all")) for o in got] == [("GONE", "all"), ("FAT", 0.07), ("BIG", 0.1), ("NEW", 0.03), ("STUCK", 0.051)]
    assert got[0]["sell"] == 1.0 and got[2]["max_value"] == 5e7


def test_the_config_holds_every_voter_of_every_year():
    seed = iv.FIXED["seed"]["books"]
    for year, keys in iv.FIXED["voters"].items():
        assert [sum(k[0] == kind for k in keys) for kind in "LN"] == [40, 20] and set(keys) <= set(seed), year
    assert all(b["cash"] + sum(h[0] for h in b["held"].values()) == pytest.approx(1, abs=1e-6) for b in seed.values())
    assert iv.voters(2026) != iv.voters(2027) and iv.voters(2030) == iv.voters(2027)
    assert pd.Timestamp(iv.FIXED["anchor"]) <= pd.Timestamp(iv.FIXED["seed"]["day"])  # the neural voters' calendar starts here


@pytest.fixture
def exchange(monkeypatch, tmp_path):
    """Forty made-up stocks that trend up, 420 sessions to 22 December 2026, and three voters that start in cash on the 16th."""
    days = pd.bdate_range(end="2026-12-22", periods=420)
    names = [f"A{chr(65 + i // 26)}{chr(65 + i % 26)}X.JK" for i in range(40)]
    walk = np.random.default_rng(1).normal(np.linspace(0.0005, 0.004, 40), 0.01, (420, 40))
    close = pd.DataFrame((1000 * np.exp(walk.cumsum(0))).round(), days, names)
    full = {"open": close, "high": close + 10, "low": close - 10, "close": close, "volume": close * 0 + 1e7, "prev": close.shift(1)}
    flat = close * 0.0
    panel = full | {"div": flat, "split": flat, "index": pd.DataFrame({"close": np.linspace(7000, 8000, 420)}, days)}
    seen = {"end": days[-1], "nets": 0}
    cut = lambda f: f.loc[:seen["end"]]
    monkeypatch.setattr(idx_panel, "load", lambda session, sessions=800: {k: cut(f) for k, f in panel.items()})
    monkeypatch.setattr(nn, "exchange", lambda p: {k: cut(f) for k, f in full.items()})
    bars = {s: pd.DataFrame({k: f[s] for k, f in panel.items() if k != "index"}) for s in names}
    monkeypatch.setattr(sb, "yahoo", lambda syms, start: {"^JKSE": cut(panel["index"])} | {s: cut(bars[s]) for s in syms if s in bars})
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(iv, "STATE", tmp_path / "votes" / "state.json")
    keys = ["L|0.85|0|5|0|5|4", "N|0|5|2|0", "N|1|10|2|2"]
    seed = {"day": "2026-12-16", "books": {k: {"cash": 1.0, "held": {}} for k in keys}}
    monkeypatch.setattr(iv, "FIXED", {"anchor": "2026-12-18", "seed": seed, "voters": {"2026": keys}})
    return seen, days, tmp_path


def _evening(day: pd.Timestamp) -> float:
    return day.tz_localize(sb.VENUE["idx"]["tz"]).timestamp() + 18 * 3600


def test_a_whole_evening_then_the_next(exchange, monkeypatch):
    seen, days, folder = exchange
    ledger = lambda: json.loads((folder / iv.BOOK.file).read_text(encoding="utf-8"))
    seen["end"] = days[-2]
    monkeypatch.setattr(sb.time, "time", lambda: _evening(seen["end"]))
    iv.tick(_evening(days[-2]))
    first = ledger()
    assert first["error"] is None and first["orders"]
    assert all(0 < o["to"] <= 0.10 and o["max_value"] > 0 for o in first["orders"])
    state = json.loads(iv.STATE.read_text(encoding="utf-8"))
    assert state["day"] == str(days[-2].date()) and all(b["held"] for b in state["books"].values())
    seen["end"] = days[-1]
    iv.tick(_evening(days[-1]))
    L = ledger()
    assert L["error"] is None and set(L["positions"]) == {o["sym"] for o in first["orders"]}
    kept = json.loads(iv.STATE.read_text(encoding="utf-8"))
    iv.STATE.unlink()                                                       # a lost file is played again from the seed
    iv.decide(days[-1], L)
    again = json.loads(iv.STATE.read_text(encoding="utf-8"))
    for k, b in kept["books"].items():
        assert b["held"].keys() == again["books"][k]["held"].keys()
        assert b["cash"] == pytest.approx(again["books"][k]["cash"], abs=1e-9)
    s = iv.status()
    assert s["rule"] == "idx-vote-book" and s["halt_pct"] == 28 and s["tier"] == "WIN" and s["venue"] == "idx" and s["positions"]

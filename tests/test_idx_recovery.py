"""Recovery Leaders, average of 128: the wish lists are the reviewer's through one real recovery, and whole evenings run on a made-up
exchange that falls and comes back. No network, no real ledger."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot, idx_panel
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_recovery as ir
from lemma.forwardtest import stock_book as sb

FIX = Path(__file__).parent / "fixtures" / "round23" / "idx_recovery.npz"
evening = lambda day: day.tz_localize(sb.VENUE["idx"]["tz"]).timestamp() + 18 * 3600


def test_the_wishes_are_the_reviewers(monkeypatch):
    z = np.load(FIX)
    D = {k: z[k] for k in ("C", "rank", "stop", "trail")} | {
        "new_high": {h: z[f"high{h}"] for h in (120, 250)}, "average": {k: z[f"average{k}"] for k in "AB"},
        **{w: {k: pd.Series(z[f"{w}_{k}"]) for k in ("ihsg", "breadth")} for w in ("weak", "fine")}}
    monkeypatch.setattr(ir, "WARM", 90)
    got = ir.target(D)
    assert len(ir.VERSIONS) == 128 and got.sum(1).max() > 0.5 and not got[90].any()
    assert np.abs(got - z["theirs"]).max() < 1e-6


def test_orders_close_gaps_over_half_a_percent():
    held = {s: {"qty": 1000.0, "price": 1000.0 * w} for s, w in {"GONE": 4, "NEAR": 5, "FAT": 9, "STUCK": 5}.items()}
    L = {"equity": 1e8, "positions": held, "orders": [{"sym": "STUCK", "sell": 1.0, "at": "open", "waits": True}]}
    got = ir.orders({"NEAR": 0.054, "FAT": 0.06, "STUCK": 0.051, "BIG": 0.25, "NEW": 0.03, "SMALL": 0.004}, L)
    size = lambda o: ("buy", o["buy"]) if "buy" in o else ("sell", o["sell"])
    assert [(o["sym"], *size(o)) for o in got] == [("GONE", "sell", 1.0), ("FAT", "sell", 0.333333), ("BIG", "buy", 0.1), ("NEW", "buy", 0.03),
                                                 ("STUCK", "buy", 0.001)]


def test_watch_board_days(monkeypatch):
    """Locked up 10%: sales fill, buys do not. Locked down 10%: nothing fills. An open fall of 10%: all fills, and the account does not stop."""
    f = pd.DataFrame({"open": [110, 105, 90, 98], "high": [110, 110, 90, 99], "low": [110, 100, 90, 90], "close": [110, 110, 90, 90], "volume": 5,
                      "prev": 100.0, "div": 0.0, "split": 0.0}, pd.bdate_range("2026-12-01", periods=4))
    monkeypatch.setattr(sb, "yahoo", lambda syms, since: {"A.JK": f, "^JKSE": f})
    got = ir.bars(["A.JK"], pd.Timestamp("2026-12-01"))
    assert got["^JKSE"] is f
    fills = [[not sb._locked(ir.BOOK, bar, side, day.date().isoformat()) for side in ("buy", "sell")] for day, bar in got["A.JK"].iterrows()]
    assert fills == [[False, True], [True, True], [False, False], [True, True]]
    assert not any(sb.impossible(ir.BOOK, bar, "2026-12-04") for _, bar in got["A.JK"].iterrows())
    f.loc[f.index[3], ["low", "close"]] = 50  # a missed rights issue still stops it
    assert sb.impossible(ir.BOOK, ir.bars(["A.JK"], f.index[0])["A.JK"].iloc[3], "2026-12-04")


@pytest.fixture
def exchange(monkeypatch, tmp_path):
    """Forty stocks that rise, fall for 100 sessions and recover, each at its own pace."""
    days = pd.bdate_range(end="2026-12-22", periods=500)
    names = [f"A{chr(65 + i // 26)}{chr(65 + i % 26)}X.JK" for i in range(40)]
    drift = np.r_[np.full(330, 0.002), np.full(100, -0.004), np.full(70, 0.012)][:, None] * np.linspace(0.6, 1.4, 40)
    close = pd.DataFrame((2000 * np.exp((drift + np.random.default_rng(1).normal(0, 0.005, (500, 40))).cumsum(0))).round(), days, names)
    full = {"open": close, "high": close + 10, "low": close - 10, "close": close, "volume": close * 0 + 1e7, "prev": close.shift(1)}
    panel = full | {"div": close * 0.0, "split": close * 0.0, "index": close.mean(axis=1).to_frame("close")}
    seen = {"end": days[-1]}
    cut = lambda f: f.loc[:seen["end"]]
    monkeypatch.setattr(idx_panel, "load", lambda session, sessions=800: {k: cut(f) for k, f in panel.items()})
    monkeypatch.setattr(nn, "exchange", lambda p: {k: cut(f) for k, f in full.items()})
    one = {s: pd.DataFrame({k: f[s] for k, f in panel.items() if k != "index"}) for s in names}
    monkeypatch.setattr(sb, "yahoo", lambda syms, since: {"^JKSE": cut(panel["index"])} | {s: cut(one[s]) for s in syms if s in one})
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(sb.time, "time", lambda: evening(seen["end"]))
    return seen, days, tmp_path / ir.BOOK.file


def test_no_orders_in_a_weak_market_then_two_evenings_of_the_recovery(exchange):
    seen, days, file = exchange
    ledger = lambda: json.loads(file.read_text(encoding="utf-8"))
    seen["end"] = days[420]
    ir.tick(evening(days[420]))
    L = ledger()
    assert L["error"] is None and L["since"] and L["orders"] == []
    file.unlink()
    for t in (-2, -1):
        seen["end"] = days[t]
        ir.tick(evening(days[t]))
        L = ledger()
        assert L["error"] is None
        if t == -2:
            first = L["orders"]
    assert first and all(ir.BAND < o["buy"] <= ir.MOST for o in first) and set(L["positions"]) == {o["sym"] for o in first}
    assert all(p["qty"] % 100 == 0 for p in L["positions"].values())
    s = ir.status()
    assert s["rule"] == "idx-recovery-all" and s["halt_pct"] == 15 and s["venue"] == "idx" and s["positions"] and s["equity0"] == 1e8


def test_breadth_counts_every_stock_that_traded(exchange):
    p = idx_panel.load(None)
    m = ir.iv.frames(p, nn.exchange(p))
    m["V"].iloc[:, :20] = 1.0  # half of them trade, but almost nothing: nobody may buy them, they still count
    m["C"].iloc[-1, :20] = 1e-6
    D = ir.signals(m)
    assert D["breadth"].iloc[-1] == 0.5 and not D["rank"][-1, :20].any() and D["rank"][-1, 20:].all()

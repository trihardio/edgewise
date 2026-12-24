"""Lean All Exchanges against the reviewer's rebuild (scripts/research/round22/review_coin_books_2/lib.py) and its own live path, offline."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import coin_ban as cb
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import lean_all as la
from lemma.forwardtest import lean_okx as lo

Z = np.load(Path(__file__).parent / "fixtures/round22/lean_all.npz")
COINS = [str(c) for c in Z["coins"]]
T = pd.Timestamp("2026-12-25 04:05", tz="UTC").timestamp()
DAY = 86_400


def test_weights_are_the_reviewers():
    venues = [{k: pd.DataFrame(Z[f"{e}_{k}"].astype(float)) for k in bml.KEYS} for e in "BGO"]
    mine = la.weights(venues, Z["member"], Z["can"])[Z["days"]]
    assert np.abs(Z["weights"]).sum(1).min() > 0.5
    assert np.abs(mine - Z["weights"]).max() < 1e-6


def test_the_account_is_the_reviewers():
    """39 days of his weights, coin moves and funding give the account of his `account` at the band of 0.1%, day by day."""
    L, px, paid_at = copy.deepcopy(fb.BLANK), dict.fromkeys(COINS, 1.0), {}
    his = np.cumprod(1 + Z["ret"])
    for d in range(len(his)):
        w = pd.Series(np.where(Z["can"][d], Z["banned"][d], 0).astype(float), COINS)
        at = T + d * DAY
        stamps = {s: [{"fundingTime": (at - 1) * 1000, "fundingRate": Z["fund"][d - 1][i], "markPrice": paid_at[s]}]
                  for i, s in enumerate(COINS)} if d else {}
        la.rebalance(L, w, px, stamps, at, 0.001, 100)
        if d:
            assert (L["days"][-1]["equity"] + L["days"][-1]["cost"]) / fb.EQUITY0 == pytest.approx(his[d - 1], abs=2e-5)
        paid_at = px
        px = {s: p * (1 + float(Z["move"][d][i])) for i, (s, p) in enumerate(px.items())}
    assert his[-1] < 0.95 and not L["killed"]


def test_band_leaves_a_near_coin_alone_and_closes_a_dropped_one():
    L = copy.deepcopy(fb.BLANK)
    px = {"AAVEUSDT": 100.0, "UNIUSDT": 10.0, "1000PEPEUSDT": 1.0}
    la.rebalance(L, pd.Series({"AAVEUSDT": 0.10, "UNIUSDT": -0.05, "1000PEPEUSDT": -0.05}), px, {}, T, 0.001, 15)
    assert L["days"][-1]["cost"] == pytest.approx(1e5 * (0.15 * 0.0015 + 0.05 * 0.0105), abs=0.01)  # a memecoin pays 1.05% a side
    had = {s: p["qty"] for s, p in L["positions"].items()}
    la.rebalance(L, pd.Series({"AAVEUSDT": 0.1009, "1000PEPEUSDT": -0.056}), px, {}, T + DAY, 0.001, 15)
    assert L["positions"]["AAVEUSDT"]["qty"] == had["AAVEUSDT"]            # 0.09% of the account off: under 0.1%
    assert L["positions"]["1000PEPEUSDT"]["qty"] == had["1000PEPEUSDT"]    # 0.6% off, and its band is 0.7%
    assert "UNIUSDT" not in L["positions"]                                 # a dropped coin is closed however small
    la.rebalance(L, pd.Series({"AAVEUSDT": 0.102}), px, {}, T + 2 * DAY, 0.001, 15)
    assert L["positions"]["AAVEUSDT"]["weight"] == pytest.approx(0.102, abs=1e-4)
    px["AAVEUSDT"] = 10.0
    L["equity"] = 0.8 * L["peak"]
    la.rebalance(L, pd.Series({"AAVEUSDT": 0.1}), px, {}, T + 3 * DAY, 0.001, 15)
    assert L["killed"] and not L["positions"]


def test_band_by_half_year():
    assert la.pick(pd.Timestamp("2026-12-31", tz="UTC")) == 0.001
    assert la.pick(pd.Timestamp("2027-01-01", tz="UTC")) == 0.002
    with pytest.raises(RuntimeError, match="2027-07-01"):
        la.pick(pd.Timestamp("2027-07-01", tz="UTC"))


@pytest.fixture
def live(tmp_path, monkeypatch):
    """The three exchanges, the lists and the loan feeds replaced; 30 days of three coins above and three below a crowd of others."""
    coins = [f"C{i:02d}USDT" for i in range(40)]
    day = pd.Timestamp(T, unit="s", tz="UTC").floor("D") - pd.Timedelta(days=1)
    days = pd.date_range(end=day, periods=30, freq="D")
    rows = pd.DataFrame([[v, s, d, 1 + i / 40, 1.0, 2 - i / 40] for v in la.VENUES for d in days for i, s in enumerate(coins)],
                        columns=["venue", "sym", "day", *bml.KEYS])
    box = {"rows": rows, "dry": [], "okx": {}, "coins": coins, "day": day}
    monkeypatch.setattr(la, "CACHE", tmp_path / "lean_all")
    monkeypatch.setattr(bml, "CACHE", tmp_path / "bml")
    monkeypatch.setattr(cb, "CACHE", tmp_path / "ban")
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path / market)
    monkeypatch.setattr(bot, "settings", lambda *a, **k: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(fb, "coins", lambda: coins)
    monkeypatch.setattr(fb, "prices", lambda: dict.fromkeys(coins, 10.0))
    monkeypatch.setattr(fb, "paid", lambda *a: {})
    monkeypatch.setattr(bml, "members", lambda month: coins)
    monkeypatch.setattr(bml, "values", lambda until, first, d, trading: rows[rows["venue"] != "okx"])
    monkeypatch.setattr(lo, "listed", lambda d, c: np.ones((len(d), len(c)), bool))
    monkeypatch.setattr(lo, "store", lambda others, on, d: (box["rows"], box["dry"]))
    monkeypatch.setattr(lo, "okx", lambda s: box["okx"])
    monkeypatch.setattr(cb, "lent", lambda: ["C39"])
    monkeypatch.setattr(cb, "loan", lambda c, d: [1.4, 0.2, 0.2])
    monkeypatch.setattr(cb, "unlocks", lambda now, ahead: {"C38": 0.06} if ahead == 30 else {})
    la.lean.cache_clear()
    yield box
    la.lean.cache_clear()


def ledger(tmp_path) -> dict:
    return json.loads((tmp_path / "crypto" / la.FILE).read_text(encoding="utf-8"))


def test_a_tick_trades_once_a_day_without_the_banned_coins(live, tmp_path):
    la.tick(T - 600)  # 03:55: too early
    assert not (tmp_path / "crypto" / la.FILE).exists()
    la.tick(T)
    L = ledger(tmp_path)
    assert L["error"] is None and L["equity"] < fb.EQUITY0
    w = {s: p["weight"] for s, p in L["positions"].items()}
    assert w["C37USDT"] > 0 > w["C00USDT"]
    assert "C39USDT" not in w and "C38USDT" not in w      # dear to borrow; 6% more supply within 30 days
    assert sum(x for x in w.values() if x > 0) == pytest.approx(0.5, abs=1e-3)
    assert set(la._load(cb._today(T))["removed"]) == {"C38USDT", "C39USDT"}
    s = la.status()
    assert s["halt_pct"] == 15 and s["tier"] == "WIN" and s["rule"] == la.RULE and "removed_today" in s
    la.tick(T + 60)
    assert ledger(tmp_path) == L


def test_a_late_exchange_stops_the_day(live, tmp_path):
    live["dry"], live["okx"] = ["C05USDT"], {live["day"] - pd.Timedelta(days=1): [1, 1, 1]}
    la.tick(T)
    assert "no OKX value of C05USDT" in ledger(tmp_path)["error"] and not ledger(tmp_path)["positions"]
    live["okx"] = {}  # a coin OKX never had a ratio for is left out
    rows = live["rows"]
    live["rows"] = rows[~((rows["venue"] == "okx") & (rows["day"] == live["day"]) & (rows["sym"] > "C30"))]
    la.tick(T + 901)
    assert "okx's values" in ledger(tmp_path)["error"]    # a quarter of the coins missing at once is a broken answer
    live["rows"] = rows
    la.tick(T + 1802)
    assert ledger(tmp_path)["error"] is None and ledger(tmp_path)["positions"]


def test_a_planned_wait_is_no_error(live, tmp_path):
    def later(now):
        raise la.Wait(300)
    la.run(T, la.FILE, 0, later, 15)
    assert ledger(tmp_path)["error"] is None and ledger(tmp_path)["next_try"] == T + 300

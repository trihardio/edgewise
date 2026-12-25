"""Coin Desk against the reviewer's rebuild (scripts/research/round23/review_costs_crypto/lib23.py) and its own live path, offline."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import coin_desk as cd
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import lean_all as la
from lemma.forwardtest import lean_okx as lo
from lemma.forwardtest import small_coin_carry as scc

Z = np.load(Path(__file__).parent / "fixtures/round23/coin_desk.npz")
COINS = [str(c) for c in Z["coins"]]
T = pd.Timestamp("2026-12-25 04:05", tz="UTC").timestamp()   # a Friday
DAY = 86_400
FLAT = pd.Series(dtype=float)


def test_leans_are_the_reviewers():
    b, g = ({k: pd.DataFrame(Z[f"{e}_{k}"].astype(float)) for k in bml.KEYS} for e in "BG")
    mine = cd.leans(b, g, Z["member"], Z["on"], Z["can"])[Z["days"]]
    assert np.abs(Z["lean"]).sum(1).min() > 0.5
    assert np.abs(mine - Z["lean"]).max() < 1e-6


def test_the_sum_and_the_account_are_the_reviewers(monkeypatch):
    """40 days of his targets, coin moves and funding give his weights and his account at the gap of 0.05, day by day."""
    monkeypatch.setattr(cd, "WIRE", 0.0)   # his account has no bills
    L, px, paid_at = copy.deepcopy(cd.BLANK), dict.fromkeys(COINS, 1.0), {}
    his = np.cumprod(1 + Z["ret"])
    for d in range(len(his)):
        bad = {c for c, x in zip(COINS, Z["bad"][d], strict=True) if x}
        w = cd.add(pd.Series(Z["flow"][d].astype(float), COINS), pd.Series(Z["his_lean"][d].astype(float), COINS), bad)
        assert np.abs(w.reindex(COINS).fillna(0).to_numpy() - Z["net"][d]).max() < 1e-6
        w = w[w.index.isin([c for c, x in zip(COINS, Z["can"][d], strict=True) if x])]
        at = T + d * DAY
        stamps = {s: [{"fundingTime": (at - 1) * 1000, "fundingRate": Z["fund"][d - 1][i], "markPrice": paid_at[s]}]
                  for i, s in enumerate(COINS)} if d else {}
        cd.rebalance(L, w, pd.Series(Z["swing"][d], COINS), px, stamps, 0.0, at)
        if d:
            assert (L["equity"] + L["days"][-1]["cost"]) / fb.EQUITY0 == pytest.approx(his[d - 1], abs=2e-5)
        paid_at = px
        px = {s: p * (1 + float(Z["move"][d][i])) for i, (s, p) in enumerate(px.items())}
    assert his[-1] < 0.98 and L["days"][-1]["interest"] == 0


def test_gap_leaves_a_near_coin_trades_a_far_one_to_the_edge_and_closes_a_dropped_one():
    sd = pd.Series({"AAVEUSDT": 0.06, "UNIUSDT": 0.06})
    w = pd.Series({"AAVEUSDT": 0.10, "UNIUSDT": -0.10})
    gap = 0.05 * (0.0015 * 0.1**2 / 0.06**2) ** (1 / 3)
    got = cd.orders(w, pd.Series({"AAVEUSDT": 0.10 - 0.9 * gap, "DOTUSDT": 0.0001}), sd)
    assert got["AAVEUSDT"] == 0.10 - 0.9 * gap
    assert got["UNIUSDT"] == pytest.approx(-0.10 + gap)
    assert got["DOTUSDT"] == 0
    assert cd.orders(FLAT, pd.Series({"DOTUSDT": 0.1}), sd).tolist() == [0]
    small = cd.orders(pd.Series({"AAVEUSDT": 0.10, "UNIUSDT": 0.001}), FLAT, sd)   # its gap is that of half the average target
    assert small["UNIUSDT"] == 0


def test_a_memecoin_costs_what_the_paper_broker_charges():
    L = copy.deepcopy(cd.BLANK)
    cd.rebalance(L, pd.Series({"1000PEPEUSDT": 0.1}), pd.Series({"1000PEPEUSDT": 0.1}), {"1000PEPEUSDT": 1.0}, {}, 0.0, T)
    assert L["days"][-1]["cost"] == pytest.approx(L["positions"]["1000PEPEUSDT"]["qty"] * 0.0015, abs=0.01)


def test_half_in_bills_earns_interest_and_tops_the_exchanges_up():
    L, w, sd = copy.deepcopy(cd.BLANK), pd.Series({"AAVEUSDT": 0.8}), pd.Series({"AAVEUSDT": 0.06})
    cd.rebalance(L, w, sd, {"AAVEUSDT": 100.0}, {}, 0.0001, T - 11 * DAY)                    # Monday 14 December
    assert L["bills"] == L["placed"] == pytest.approx(L["equity"] / 2)
    assert L["positions"]["AAVEUSDT"]["weight"] > 0.76                                       # sized on the whole account
    bills = L["bills"]
    cd.rebalance(L, w, sd, {"AAVEUSDT": 90.0}, {}, 0.0002, T - 9 * DAY)
    assert L["interest"] == pytest.approx(bills * 0.0001 * 2) and L["bills"] == pytest.approx(bills + L["interest"])
    assert not L["asked"]                                                                    # 84% of the exchange money is left
    L["peak"] = L["equity"]
    cd.rebalance(L, w, sd, {"AAVEUSDT": 80.0}, {}, 0.0, T - 6 * DAY)                         # Saturday the 19th: under 75%
    assert L["asked"] and L["emergencies"] == 1
    had = L["bills"]
    cd.rebalance(L, w, sd, {"AAVEUSDT": 80.0}, {}, 0.0, T - 5 * DAY)                         # Sunday: nothing arrives
    assert L["asked"] and L["bills"] == had
    cd.rebalance(L, w, sd, {"AAVEUSDT": 80.0}, {}, 0.0, T - 4 * DAY)
    assert not L["asked"] and L["emergencies"] == 1
    assert L["bills"] == L["placed"] == pytest.approx(L["equity"] / 2) and L["bills"] < had
    L["peak"] = L["equity"]
    cd.rebalance(L, w, sd, {"AAVEUSDT": 85.0}, {}, 0.0, T + 7 * DAY)                         # the first trade of January evens out
    assert L["bills"] == L["placed"] == pytest.approx(L["equity"] / 2) and L["emergencies"] == 1


def test_stops_for_good_at_the_halt():
    L, w, sd = copy.deepcopy(cd.BLANK), pd.Series({"AAVEUSDT": 1.0}), pd.Series({"AAVEUSDT": 0.06})
    cd.rebalance(L, w, sd, {"AAVEUSDT": 100.0}, {}, 0.0, T)
    cd.rebalance(L, w, sd, {"AAVEUSDT": 80.0}, {}, 0.0, T + DAY)
    assert L["killed"] and not L["positions"]
    assert not L["asked"] and L["emergencies"] == 0    # 60% of the exchange money is left, and nothing is held that needs more


@pytest.fixture
def live(tmp_path, monkeypatch):
    """Every feed replaced: 40 members with 30 days of ratios on both exchanges, ten of them not on OKX."""
    coins = [f"C{i:02d}USDT" for i in range(40)]
    day = pd.Timestamp(T, unit="s", tz="UTC").floor("D") - pd.Timedelta(days=1)
    days = pd.date_range(end=day, periods=30, freq="D")
    rows = [[v, s, d, 1 + i / 10, 1.0, 1.0] for v in ("binance", "gate") for d in days for i, s in enumerate(coins)]
    known = pd.DataFrame(rows, columns=["venue", "sym", "day", *bml.KEYS])
    monkeypatch.setattr(bml, "CACHE", tmp_path)
    monkeypatch.setattr(bml, "members", lambda month: coins)
    monkeypatch.setattr(bml, "values", lambda *a: known)
    monkeypatch.setattr(lo, "listed", lambda d, c: np.tile(np.arange(len(c)) < 30, (len(d), 1)))
    monkeypatch.setattr(fb, "coins", lambda: coins)
    monkeypatch.setattr(fb, "prices", lambda: dict.fromkeys(coins, 10.0))
    monkeypatch.setattr(fb, "paid", lambda *a: {})
    monkeypatch.setattr(scc, "bill", lambda now: 0.0001)
    monkeypatch.setattr(la, "flags", lambda now, syms: {s: "borrowing costs 200% a year" for s in syms if s == "C39USDT"})
    close = pd.DataFrame(10.0, pd.date_range(end=day, periods=40, freq="D"), coins)
    monkeypatch.setattr(cd, "flow", lambda now: (pd.Series({"C00USDT": 0.2, "C39USDT": 0.2, "C20USDT": -0.2}), close))
    monkeypatch.setattr(bot, "ROOT", tmp_path)
    monkeypatch.setattr(bot, "DIR", tmp_path)     # its lock too: the running app holds the real one for minutes
    monkeypatch.setattr(bot, "settings", lambda: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(bot, "_read", lambda f, d: json.loads((tmp_path / f).read_text("utf-8")) if (tmp_path / f).exists() else d)
    monkeypatch.setattr(bot, "_write", lambda f, L: (tmp_path / f).write_text(json.dumps(L), encoding="utf-8"))
    lean = cd.lean   # a test may put another in its place
    lean.cache_clear()
    yield known
    lean.cache_clear()


def test_live_path_trades_once_a_day_and_shows_the_split(live):
    cd.tick(T - 300)                                    # 04:00 is too early
    assert cd.status()["state"] == "waiting" and cd.status()["on_exchanges"] == 0
    cd.tick(T)
    s = cd.status()
    held = {p["symbol"]: p["weight"] for p in s["positions"]}
    assert s["error"] is None and s["state"] == "running" and s["removed_today"] == 1
    assert "BINANCE:C39USDT.P" not in held and held["BINANCE:C38USDT.P"] > 0
    assert s["on_exchanges"] == pytest.approx(s["equity"] / 2, abs=0.02) == s["in_bills"] and s["top_up"] == 0
    assert s["bill_rate_pct"] == 3.65
    cd.tick(T + 600)
    assert len(cd.status()["days"]) == 1


def test_missing_values_stop_the_day_and_leave_the_ledger(live, monkeypatch):
    day = live["day"].max()
    late = live[(live["venue"] != "gate") | (live["day"] != day) | (live["sym"] > "C15USDT")]
    monkeypatch.setattr(bml, "values", lambda *a: late)
    cd.tick(T)
    s = cd.status()
    assert "only 24 of 40 coins trade" in s["error"] and s["next_try"] == T + fb.RETRY and not s["positions"]


def test_a_treasury_site_that_is_down_does_not_hold_up_the_trade(live, monkeypatch):
    def down(now):
        raise RuntimeError("Treasury down")

    monkeypatch.setattr(cd, "lean", lambda day: pd.Series({"C01USDT": 0.1, "C02USDT": -0.1}))
    rate = scc.bill
    monkeypatch.setattr(scc, "bill", down)
    cd.tick(T)                                          # no rate has ever been read: wait
    assert "Treasury down" in cd.status()["error"] and not cd.status()["positions"]
    monkeypatch.setattr(scc, "bill", rate)
    cd.tick(T + fb.RETRY)
    monkeypatch.setattr(scc, "bill", down)
    cd.tick(T + DAY)
    s = cd.status()
    assert s["error"] is None and len(s["days"]) == 2 and s["bill_rate_pct"] == 3.65

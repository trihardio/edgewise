"""The Leaders books make the lab's trades. The fixture is 49 real stocks from the lab's panel (2022-12 to 2024-07) with the
trades and equity that round19/idx52w/sim.py itself gives on them. No network, no ledger."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import idx_leaders as il
from edgewise.forwardtest import stock_book as sb

FIXTURE = Path(__file__).parent / "fixtures/round19/idx_leaders.npz"


@pytest.fixture(scope="module")
def lab():
    z = np.load(FIXTURE)
    days = pd.DatetimeIndex(z["days"])
    m = {k: pd.DataFrame(z[k].astype(float), days, z["names"]) for k in "OHLCRV"}
    return m, int(z["start"]), json.loads(str(z["expect"]))


@pytest.mark.parametrize("book", il.BOOKS, ids=lambda b: b.rule)
def test_same_trades_as_the_lab(lab, book, monkeypatch):
    m, start, expect = lab
    # the config holds only today's price limits, which are tighter than those of 2024
    monkeypatch.setattr(sb, "impossible", lambda *a: False)
    cfg = sb._idx_cfg()
    monkeypatch.setattr(sb, "_idx_cfg", lambda: cfg)
    f = il.features(m)
    breadth = f.pop("breadth")
    assert breadth.iloc[start:]["breadth"].between(0.01, 0.99).all()
    q = m["R"].ffill() / m["C"].ffill()               # the lab's total-return prices to quoted ones
    step = (q.shift(1) / q).fillna(1)                 # a dividend or split shows as a step: played as a split
    bars = {"open": m["O"] * q, "high": m["H"] * q, "low": m["L"] * q, "close": m["R"], "volume": m["V"],
            "prev": m["R"].ffill().shift(1) / step, "split": step.where((step - 1).abs() > 2e-5, 0.0)}
    f = {k: v * q if k in ("close", "atr14", "trail", "ma100") else v for k, v in f.items()}
    slots, pyramid = (5, True) if book.rule == "idx-leaders-five" else (10, False)
    L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}
    days, added = m["C"].index, set()
    for t in range(start, len(days)):
        need = set(L["positions"]) | {o["sym"] for o in L["orders"]}
        today = {s: pd.Series({k: v[s].iloc[t] for k, v in bars.items()}) for s in need if np.isfinite(m["C"][s].iloc[t])}
        if t > start:
            sb.play(book, L, today, str(days[t].date()))
        added |= {(s, p["day"]) for s, p in L["positions"].items() if p["stop"] >= p["open"]}
        L["orders"] = [o for o in L["orders"] if o.get("waits")]
        L["orders"] += il.orders(pd.DataFrame({k: v.iloc[t] for k, v in f.items()}), copy.deepcopy(L), slots, pyramid)
    want = expect[book.rule]
    mine = {(t["sym"], t["opened"], t["closed"]) for t in L["trades"]}
    assert mine == {(s, i, o) for s, i, o, _, why in want["trades"] if why != "open"} and len(mine) == 16
    assert {(s, p["day"]) for s, p in L["positions"].items()} == {(s, i) for s, i, _, _, why in want["trades"] if why == "open"}
    assert added == {(s, i) for s, i, _, n, _ in want["trades"] if n > 1}
    equity = np.array([1e8] + [d["equity"] for d in L["days"]])
    assert np.abs(equity / np.array(want["equity"]) - 1).max() < 0.002


def _row(**kw):
    return {"close": 1000.0, "atr14": 20.0, "trail": 900.0, "ma100": 800.0, "value": 1e10, "near": 0.99, "buy": np.nan} | kw


def test_sales_adds_and_free_slots():
    held = {s: {"qty": 20_000, "price": 1000.0, "paid": 18e6, "open": 900.0, "stop": 800.0} for s in ("WIN", "DONE", "OUT", "STUCK")}
    held["DONE"]["stop"] = 900.0
    L = {"equity": 1e8, "cash": 2e7, "positions": held, "orders": [{"sym": "STUCK", "sell": 1.0, "at": "open", "waits": True}]}
    x = pd.DataFrame({"WIN": _row(), "DONE": _row(), "OUT": _row(trail=1001.0), "STUCK": _row(trail=1001.0),
                      "A": _row(buy=0.95), "B": _row(buy=0.99), "C": _row(buy=0.97), "D": _row(buy=0.91)}).T.astype(float)
    got = il.orders(x, L, 5, True)
    assert [(o["sym"], "sell" in o) for o in got] == [("OUT", True), ("WIN", False), ("B", False), ("C", False), ("A", False)]
    assert got[1]["buy"] == pytest.approx(0.09) and got[1]["stop_to_open"]     # half of the first Rp 18 m, once: DONE gets none
    assert got[2] | {"why": ""} == {"sym": "B", "buy": 0.2, "max_value": 5e8, "stop_dist": 100.0, "slots": 5, "at": "open", "why": ""}
    assert not any("stop_to_open" in o for o in il.orders(x, L, 5, False))


def test_dividends_are_added_back_and_the_last_row_is_the_quoted_price():
    days = pd.bdate_range("2026-01-01", periods=4)
    c = pd.DataFrame({"X": [100.0, 100.0, 90.0, 90.0]}, days)
    p = {k: c for k in ("open", "high", "low", "close")} | {"volume": c * 0 + 1, "div": c * 0}
    p["div"] = pd.DataFrame({"X": [0.0, 0.0, 10.0, 0.0]}, days)
    got = il.total_return(p)["C"]["X"]
    assert got.iloc[-1] == 90 and got.iloc[0] == pytest.approx(90)             # -10% on the price, +10% from the dividend after tax

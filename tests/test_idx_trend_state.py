"""The IDX trend books against the reviewer's own code: 60 real stocks to 2025-10-31, his features and his simulator's trades."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import idx_trend_state as m
from edgewise.forwardtest import stock_book as sb

Z = np.load(Path(__file__).parent / "fixtures/round19/idx_trend_state.npz")
DAYS, NAMES = pd.DatetimeIndex(Z["days"]), [f"{n}.JK" for n in Z["names"]]
BOOKS = {"O": "open", "H": "high", "L": "low", "C": "close"}


def panel(t: int) -> dict[str, pd.DataFrame]:
    f = lambda x: pd.DataFrame(np.asarray(x, float)[: t + 1], index=DAYS[: t + 1], columns=NAMES)
    P = {name: f(Z[k]) for k, name in BOOKS.items()} | {"volume": f(Z["V"] * 100), "div": f(Z["div"])}
    return P | {"index": pd.DataFrame({"close": Z["index"][: t + 1]}, index=DAYS[: t + 1])}


def blank(equity: float = 1e8) -> dict:
    return copy.deepcopy(sb.BLANK) | {"cash": equity, "equity": equity, "peak": equity}


def test_candidates_and_scores_are_the_reviewers():
    for i, t in enumerate(Z["at"]):
        F = m.facts(m.adjusted(panel(t)))
        for k in ("mom", "calm", "sum"):
            np.testing.assert_allclose(F[k], Z[k][i], atol=2e-3, err_msg=f"{k} on {DAYS[t].date()}")
    assert np.isfinite(Z["mom"]).sum() > 50  # the days really had candidates


def test_the_paper_account_makes_the_simulators_trades(monkeypatch):
    """Five versions in one ledger, played by stock_book, against five separate Rp 20m accounts in the reviewer's simulator."""
    monkeypatch.setattr(m, "picks", lambda book, year: list(Z["versions"]))
    monkeypatch.setattr(sb, "impossible", lambda *a: False)  # today's 7% lower limit did not hold in 2025
    cfg = sb._idx_cfg()
    monkeypatch.setattr(sb, "_idx_cfg", lambda: cfg)
    L, start = blank(), int(Z["start"])
    fac = 1 - Z["div"][1:] / Z["C"][:-1]
    for t in range(start - 1, len(DAYS)):
        if t >= start:
            bars = {}
            for s in set(L["positions"]) | {o["sym"] for o in L["orders"]}:
                j = NAMES.index(s.split("#")[0])
                # his shares grow with dividends, which a small split does too
                split = 1 / fac[t - 1, j] if fac[t - 1, j] < 1 else 0.0
                bars[s] = pd.Series({n: float(Z[k][t, j]) for k, n in BOOKS.items()}
                                    | {"volume": float(Z["V"][t, j]), "prev": float(Z["C"][t - 1, j]), "split": split, "div": 0.0})
            sb.play(m.TREND, L, bars, DAYS[t].date().isoformat())
        L["orders"] = [o for o in L["orders"] if o.get("waits")]
        L["orders"] += m.orders(m.facts(m.adjusted(panel(t))), copy.deepcopy(L), "trend", 1e8)
    mine = {(int(x["sym"].split("#")[1]), x["sym"].split("#")[0], x["opened"], x["closed"]) for x in L["trades"]}
    his = {(int(v), NAMES[j], DAYS[a].date().isoformat(), DAYS[b].date().isoformat()) for v, j, a, b in Z["closed"]}
    assert len(his) > 20
    assert len(mine & his) >= 0.9 * len(mine | his)
    worth = [m.money(L, i, 1e8) for i in range(1, 6)]
    assert sum(worth) == pytest.approx(L["equity"], rel=1e-6)
    np.testing.assert_allclose(worth, Z["equity"][:, -1], rtol=0.02)


def test_versions_keep_their_own_slots_and_sell_their_own_holding(monkeypatch):
    monkeypatch.setattr(m, "picks", lambda book, year: ["mom|10|1|0|3", "sum|10|1|0|3", *["mom|10|1|1|3"] * 3])
    t = int(Z["at"][1])
    F = m.facts(m.adjusted(panel(t)))
    F["bull"] = False
    out = m.orders(F, blank(), "trend", 1e8)
    assert {o["sym"].split("#")[1] for o in out} == {"1", "2"}  # the gated versions stay in cash
    best = f"{NAMES[int(np.nanargmax(F['mom']))]}#1"
    first = next(o for o in out if o["sym"] == best)
    assert first["stop_dist"] == pytest.approx(3 * F["atr"][NAMES.index(best[:-2])])
    held = {"qty": 100.0, "paid": 1e6, "got": 0.0, "price": 10_000.0, "day": DAYS[t - 5].date().isoformat(), "stop": 1.0}
    L = blank() | {"cash": 9.8e7, "positions": {best: copy.deepcopy(held), best[:-1] + "2": copy.deepcopy(held)}}
    F["s100"][NAMES.index(best[:-2])] = np.inf  # both versions leave under the 100-day average
    assert {o["sym"] for o in m.orders(F, L, "trend", 1e8) if "sell" in o} == {best, best[:-1] + "2"}
    L["orders"] = [{"sym": best, "sell": 1.0, "at": "open", "waits": True}]
    again = m.orders(F, L, "trend", 1e8)
    assert [o["sym"] for o in again if "sell" in o] == [best[:-1] + "2"]
    assert sum(o["sym"].endswith("#1") for o in again) <= 9  # the holding nobody bought still has its slot


def test_picks_and_status(monkeypatch, tmp_path):
    for book in ("trend", "rescue"):
        assert len(m.picks(book, 2026)) == 5 and m.picks(book, 2026) == m.picks(book, 2027) == m.picks(book, 2030)
    p = {"qty": 100.0, "paid": 1e6, "got": 0.0, "price": 11_000.0, "day": "2026-12-23", "stop": 1.0, "weight": 0.01}
    L = blank() | {"positions": {"BBCA.JK#2": p}}
    monkeypatch.setattr(m.bot, "_read", lambda *a: json.loads(json.dumps(L)))
    out = m.status()
    assert out["positions"][0]["symbol"] == "BBCA.JK" and out["positions"][0]["version"] == 2
    assert [v["equity"] for v in out["versions"]] == [2e7, 2.01e7, 2e7, 2e7, 2e7]

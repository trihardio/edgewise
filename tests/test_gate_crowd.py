"""Gate Crowd Book against the reviewer's rebuild (scripts/research/round22/review_crypto_new/round.py) and its own live path, offline."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import gate_crowd as gc
from lemma.forwardtest import miner_all as ma
from lemma.forwardtest import ml_crypto as ml

Z = np.load(Path(__file__).parent / "fixtures/round22/gate_crowd.npz")
DAY = pd.Timedelta(days=1)
TODAY = pd.Timestamp("2026-12-25", tz="UTC")
T = TODAY.timestamp() + 700


def test_weights_are_the_reviewers():
    """His inputs of 90 days to 22 December 2026, and the ten facts of three Januaries."""
    D = {k: pd.DataFrame(Z[k].astype(float)) for k in (*gc.KEYS, "qv", "med")}
    for year, picks in json.loads(str(Z["picks"])).items():
        mine, his = gc.weights(D, Z["member"], picks)[-1], Z[f"w{year}"]
        assert np.abs(his).sum() > 0.6
        assert np.abs(mine - his).max() < 1e-6, year


def test_the_choice_by_year():
    known = json.loads(str(Z["picks"]))
    assert gc.pick(pd.Timestamp("2026-12-31", tz="UTC")) == known["2026"]
    assert gc.pick(pd.Timestamp("2027-01-01", tz="UTC")) == known["2027"]
    with pytest.raises(RuntimeError, match="2028"):
        gc.pick(pd.Timestamp("2028-01-01", tz="UTC"))


class Gate:
    """Gate's hourly rows for 40 coins; a coin's number sets how one-sided its liquidations are."""

    def __init__(self) -> None:
        self.factor, self.missing, self.extra, self.asked = 1.0, 0, 0.0, 0

    def ask(self, path: str, **q):
        self.asked += 1
        if path == "tickers":
            return [{"contract": f"C{i:02d}_USDT", "total_size": "500"} for i in range(40)]
        if path.startswith("contracts/"):
            return {"status": "trading", "in_delisting": False}
        i = int(q["contract"][1:3])
        first = pd.Timestamp(q["from"], unit="s", tz="UTC")
        assert q["limit"] <= 2000 and q["interval"] == "1h"
        t = pd.date_range(first, periods=q["limit"] + 2, freq="h")  # Gate gives two rows more than asked
        t = t[t < TODAY + pd.Timedelta(minutes=10)]
        if self.missing and i == 7:
            t = t[: -1 - self.missing]
        return [{"time": int(x.timestamp()), "long_liq_usd": 100 * i + (self.extra if x == TODAY - pd.Timedelta(hours=1) else 0),
                 "short_liq_usd": 100 * (40 - i), "open_interest": 500 * self.factor, "open_interest_usd": 1e6 * self.factor * (1 + (x.hour == 23)), "long_users": 500 + i, "short_users": 400}
                for x in t]


@pytest.fixture
def live(tmp_path, monkeypatch):
    coins, g = [f"C{i:02d}USDT" for i in range(40)], Gate()
    days = pd.date_range(end=TODAY - DAY, periods=ma.DAYS, freq="D")
    bars = pd.DataFrame([[s, d, 10.0, 1e7 + i] for i, s in enumerate(coins) for d in days], columns=["sym", "day", "close", "qv"])
    monkeypatch.setattr(gc, "CACHE", tmp_path / "gate")
    monkeypatch.setattr(bml, "ask", g.ask)
    monkeypatch.setattr(ml, "kept", lambda *a: bars)
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path / market)
    monkeypatch.setattr(bot, "settings", lambda *a, **k: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(fb, "coins", lambda: coins)
    monkeypatch.setattr(fb, "prices", lambda: dict.fromkeys(coins, 10.0))
    monkeypatch.setattr(fb, "paid", lambda *a: {})
    return g


def ledger(tmp_path) -> dict:
    return json.loads((tmp_path / "crypto" / gc.FILE).read_text(encoding="utf-8"))


def test_reads_the_day_twice_and_trades_once(live, tmp_path):
    gc.tick(T - 300)  # 00:06: too early
    assert not live.asked
    gc.tick(T)
    L = ledger(tmp_path)
    assert L["error"] is None and not L["positions"] and L["next_try"] == T + gc.GAP
    gc.tick(T + gc.GAP)
    L = ledger(tmp_path)
    w = {s: p["weight"] for s, p in L["positions"].items()}
    assert L["error"] is None and w["C00USDT"] > 0 > w["C39USDT"]  # long where shorts were forced out
    assert sum(w.values()) == pytest.approx(0, abs=1e-3)
    kept = pd.read_parquet(tmp_path / "gate/days.parquet")
    assert kept.groupby("sym").size().eq(gc.READ).all()
    row = kept[(kept["sym"] == "C03USDT") & (kept["day"] == TODAY - DAY)].iloc[0]
    assert row["long_liq_usd"] == 24 * 300 and row["open_interest_usd"] == 2e6  # the day added up; the hour of 23:00
    n = live.asked
    gc.tick(T + 2000)
    assert live.asked == n and ledger(tmp_path) == L
    assert gc.status()["halt_pct"] == 15 and gc.status()["rule"] == gc.RULE


def test_an_unfinished_or_moving_day_stops_with_an_error(live, tmp_path):
    live.missing = 2
    gc.tick(T)
    assert "not complete: C07USDT" in ledger(tmp_path)["error"]
    live.missing = 0
    gc.tick(T + 901)
    assert ledger(tmp_path)["error"] is None
    live.extra = 5000.0  # Gate goes on filling in the last hour
    gc.tick(T + 901 + gc.GAP)
    assert "still changes the hours" in ledger(tmp_path)["error"] and not ledger(tmp_path)["positions"]
    gc.tick(T + 2 * 901 + gc.GAP)
    assert ledger(tmp_path)["error"] is None and ledger(tmp_path)["positions"]


def test_a_coin_at_the_edge_of_the_scale_limit_does_not_stop_the_day(live, tmp_path):
    live.factor = 1 / 1.19  # served as it is
    gc.tick(T)
    live.factor = 1 / 1.21  # over the limit now: rescaled, so 21% higher than the first reading
    gc.tick(T + gc.GAP + 1)
    assert ledger(tmp_path)["error"] is None and ledger(tmp_path)["positions"]


def test_open_interest_keeps_the_scale_of_the_ticker(live):
    """Stored days stay as first read; a day served on another scale is brought back to the ticker's."""
    coins = fb.coins()
    for day, now, factor in ((TODAY - 2 * DAY, T - 86_400, 1.0), (TODAY - DAY, T, 0.5)):
        live.factor = factor
        with pytest.raises(gc.la.Wait):
            gc.values(coins, day, now)
        known = gc.values(coins, day, now + gc.GAP)
    assert known["open_interest_usd"].to_numpy() == pytest.approx(2e6)
    assert len(known) == 40 * (gc.READ + 1)

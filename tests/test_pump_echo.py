"""Pump Echo: the model and the bets of the reviewer's rebuild, Kalshi's fee, and one day of the paper account on a made-up exchange."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import pump_echo as pe

FX = json.loads((Path(__file__).parent / "fixtures/round21/pump_echo.json").read_text(encoding="utf-8"))


def at(text: str) -> float:
    return datetime.fromisoformat(text).replace(tzinfo=UTC).timestamp()


def test_the_model_is_the_reviewers():
    c = pe.config()
    for h in pe.HOURS.values():
        got = pe.weights(h, c["refit"][str(h)], c["prints"][pe.PETROL], c["rows"])
        assert got == pytest.approx(FX["weights"][str(h)], abs=1e-9)
    for s in pe.SERIES:
        u = pe.echoes(c["prints"][s])
        assert all(u[pd.Timestamp(d)] == pytest.approx(v, abs=1e-9) for d, v in FX["u"][s].items())


def test_every_bet_of_six_days_is_the_reviewers():
    by: dict = {}
    for day, h, t, bid, ask, P, vol in FX["lines"]:
        by.setdefault((day, h), []).append({"t": t, "bid": bid, "ask": ask, "P": P, "max_yes": 0.01 * vol, "max_no": 0.01 * vol})
    total = 0
    for k in FX["bets"]:
        got = [[b["t"], b["side"], b["n"]] for b in pe.bets(by.get((k["day"], k["h"]), []), k["edge"], k["equity"])]
        assert got == k["bets"]
        total += len(got)
    assert total > 100


def test_the_refit_comes_every_five_days_and_never_reaches_back():
    first = pe.config()["refit"]["12"]
    assert [pe.refit_day(12, pe.ahead(first, n)) for n in (0, 4, 5, 11)] == [first, first, pe.ahead(first, 5), pe.ahead(first, 10)]
    with pytest.raises(RuntimeError, match="no model"):
        pe.refit_day(12, pe.ahead(first, -1))


def test_kalshis_fee():
    assert pe.paid(100, 0.5) == pytest.approx((51.75, 1.75))
    assert pe.paid(0.1, 0.5) == pytest.approx((0.0518, 0.0018))  # 0.00175 of fee, then the balance goes to a hundredth of a cent


class Kalshi:
    """A petrol day with two strikes, and diesel with none that traded."""

    def __init__(self):
        self.settled, self.late, self.size, self.calls = [], False, "1000.00", 0
        self.day = "26DEC25"

    def market(self, s, day, x, **k):
        d = pe.day_of(f"{s}-{day}")
        return {"ticker": f"{s}-{day}-{x}", "event_ticker": f"{s}-{day}", "volume_fp": "5000.00", "yes_bid_dollars": "0.6000",
                "yes_ask_dollars": "0.6100", "yes_bid_size_fp": self.size, "yes_ask_size_fp": self.size,
                "open_time": f"{pe.ahead(d, -1)}T13:00:00Z", **k}

    def result(self, s, day, value, xs, when):
        for x in xs:
            yes = value > float(x)
            self.settled.append(self.market(s, day, x, result="yes" if yes else "no", expiration_value=str(value),
                                            settlement_value_dollars="1.0000" if yes else "0.0000", settlement_ts=when))

    def get(self, path, **q):
        self.calls += 1
        if path == "exchange/status":
            return {"trading_active": True}
        if path == "markets":
            if q["status"] == "settled":
                return {"markets": [m for m in self.settled if m["event_ticker"].startswith(q["series_ticker"] + "-")]}
            return {"markets": [self.market(q["series_ticker"], self.day, x) for x in ("3.3500", "3.3600")]}
        assert path == "markets/candlesticks"
        stamps = [t for t in range(q["start_ts"] // 3600 * 3600, q["end_ts"] + 1, 3600)]
        stamps = stamps[:-2] if self.late else stamps
        bar = {"yes_bid": {"close_dollars": "0.6000"}, "yes_ask": {"close_dollars": "0.6100"}, "volume_fp": "2000.00" if not self.late else "1.00"}
        return {"markets": [{"market_ticker": t, "candlesticks": [bar | {"end_period_ts": s} for s in stamps]}
                            for t in q["market_tickers"].split(",")]}


@pytest.fixture
def desk(monkeypatch, tmp_path):
    k = Kalshi()
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(pe, "get", k.get)
    k.result(pe.PETROL, "26DEC24", 3.37, ["3.3600", "3.3800"], "2026-12-24T14:20:00Z")
    k.result(pe.DIESEL, "26DEC24", 5.00, ["4.9900"], "2026-12-24T14:20:00Z")

    def run(text: str) -> dict:
        pe.tick(at(text))
        return bot._read(pe.FILE, {})
    k.run = run
    return k


def test_a_day_of_the_account(desk):
    L = desk.run("2026-12-24 17:01")
    assert L["error"] is None and L["prints"][pe.PETROL] == {"2026-12-24": 3.37} and len(L["rows"]["2026-12-24"]["12"]) == 2
    assert L["lots"] and {b["p"] for b in L["lots"]} <= {0.61, 0.4}  # the ask, or one minus the bid
    for b in L["lots"]:
        assert b["n"] <= 20 and b["cost"] <= 0.05 * 500 + 1e-6 and b["day"] == "2026-12-25"  # 1% of 2,000 contracts, 5% of a tenth
    calls = desk.calls
    assert desk.run("2026-12-24 17:30") == L and desk.calls == calls  # one decision an hour
    assert desk.run("2026-12-24 18:10") == L
    held, cost = L["lots"], sum(b["cost"] for b in L["lots"])
    assert pe.status()["positions"][0]["symbol"].startswith("KALSHI:KX")
    assert desk.run("2026-12-25 12:10")["lots"] == held  # nothing settled yet
    desk.result(pe.PETROL, "26DEC25", 3.30, ["3.3500", "3.3600"], "2026-12-25T14:20:00Z")
    desk.result(pe.DIESEL, "26DEC25", 5.00, ["3.3500", "3.3600"], "2026-12-25T14:20:00Z")
    assert desk.run("2026-12-25 14:25")["lots"] == held  # settled five minutes ago: the rest may still come
    L = desk.run("2026-12-25 14:45")
    won = sum(b["n"] for b in held if (b["side"] == "yes") == (b["s"] == pe.DIESEL))
    assert not L["lots"] and L["closed"] == len(held)
    assert L["equity"] == pytest.approx(5000 + won - cost) == pytest.approx(sum(L["acc"].values()))
    assert [(d["day"], d["bets"], d["checks"], d["missed"]) for d in L["days"]] == [("2026-12-25", len(held), 1, 4)]
    assert pe.status()["return_pct"] == pytest.approx(100 * (L["equity"] / 5000 - 1), abs=1e-3)


def test_both_settings_together_take_no_more_than_the_size_shown(desk):
    desk.size = "7.00"
    lots, took = desk.run("2026-12-24 17:01")["lots"], {}
    for b in lots:
        took[b["t"], b["side"]] = took.get((b["t"], b["side"]), 0) + b["n"]
    assert took and max(took.values()) <= 7


def test_late_data_means_no_bet_and_another_try(desk):
    kept, desk.settled = desk.settled, []
    L = desk.run("2026-12-24 17:01")
    assert "not out yet" in L["error"] and not L["lots"] and L["next_try"] > at("2026-12-24 17:01")
    desk.settled, desk.late = kept, True
    L = desk.run("2026-12-24 17:10")
    assert "volume is not out yet" in L["error"] and not L["lots"]
    desk.late = False
    L = desk.run("2026-12-24 17:15")
    assert L["error"] is None and L["lots"]


def test_the_account_stops_for_good_after_its_worst_fall(desk):
    L = pe.BLANK | {"next_day": "2026-12-24", "prints": {s: {"2026-12-24": 1.0} for s in pe.SERIES}, "days": [], "log": [],
                    "trades": [{"day": "2026-12-24", "side": "yes", "cost": 800.0, "fee": 1.0, "pnl": -751.0}]}
    pe.book_days(L, at("2026-12-24 15:00"))
    assert L["killed"]
    bot._write(pe.FILE, L)
    assert not desk.run("2026-12-24 17:01")["lots"]


def test_status_says_it_is_a_long_shot_and_not_a_year(desk):
    s = pe.status()
    assert s["tier"] == "MOONSHOT" and s["equity"] == 5000 and s["state"] == "waiting"
    assert "not a year" in s["tested"]["window"] and "176 days" in s["note"]

"""Calm in Bulls: the reviewer's coins from his own prices, and one account through a stop, a renewal and a shut gate. No network."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import calm_bulls as cb

FIX = Path(__file__).parent / "fixtures/round21/calm_bulls.npz"
START = 1_798_070_520.0  # 24 December 2026, 00:02 UTC


@pytest.mark.parametrize("n", [0, 1])
def test_the_coins_are_the_reviewers(n):
    """20 November 2024 and 20 July 2025 at 00:00, all five versions of 2027 (scripts/research/round21/wire_calm_bulls.py)."""
    z = np.load(FIX)
    close, qv = (pd.DataFrame(z[f"{k}{n}"].astype(float), columns=z[f"sym{n}"]) for k in ("close", "qv"))
    for k, (days, top, short, _, _) in enumerate(cb.PICKS["2027"]):
        longs, shorts = cb.choose(close, qv, days, top, short)
        assert sorted(longs) == z[f"long{n}{k}"].tolist() and sorted(shorts) == z[f"short{n}{k}"].tolist()


class Feed:
    """Ten coins at 100, one version, the gate and the prices as set."""

    def __init__(self, monkeypatch, tmp_path):
        self.px = {f"C{i}USDT": 100.0 for i in range(10)}
        self.high, self.stamps, self.btc, self.listed = {}, {}, (2.0, 1.0), list(self.px)
        calm, wild = [f"C{i}USDT" for i in range(2)], [f"C{i}USDT" for i in range(6, 10)]
        for where, what, fn in ((bot, "DIR", tmp_path), (bot, "settings", lambda *a: {"running": True}), (bot, "lid_closed", lambda: False),
                                (cb, "PICKS", {"2026": [[90, 100, 0.4, 0.5, "bull"]], "2027": [[90, 100, 0.4, 0.5, "bull"]]}),
                                (cb, "PARTS", 2), (cb, "bitcoin", lambda today: self.btc), (cb, "bars", lambda today: (None, None)),
                                (cb, "choose", lambda *a: (calm, wild)), (cb.fb, "coins", lambda: self.listed),
                                (cb.fb, "prices", lambda: dict(self.px)), (cb.fb, "paid", lambda held, a, b: self.stamps),
                                (cb.cn, "klines", self.klines)):
            monkeypatch.setattr(where, what, fn)

    def klines(self, sym, interval, start, limit):
        return [[int(start + i * 3600) * 1000, "0", str(self.high.get(sym, 100.0))] for i in range(limit)]


@pytest.fixture
def feed(monkeypatch, tmp_path):
    return Feed(monkeypatch, tmp_path)


def ledger():
    return bot._read(cb.FILE, {})


def test_a_stop_closes_one_short_and_nothing_is_resized(feed):
    cb.tick(START)
    L = ledger()
    assert len(L["parts"]) == 1 and L["error"] is None
    lots = next(iter(L["parts"].values()))[0]["lots"]
    assert lots["C0USDT"][0] == 125.0 and lots["C9USDT"][0] == -62.5  # half of 50,000 in two coins, half in four
    assert L["equity"] == pytest.approx(100_000 - 50_000 * 0.0015)

    feed.px["C9USDT"], feed.high["C9USDT"] = 160.0, 150.0   # touched, and dearer when the hour is over
    stamp = {"fundingTime": (START + 3_480) * 1000, "fundingRate": "0.01", "markPrice": "100"}
    feed.stamps = {"C0USDT": [stamp], "C8USDT": [stamp, stamp | {"fundingTime": (START - 120) * 1000}]}  # an old stamp is not paid
    cb.tick(START + 3_600)
    L2 = ledger()
    assert L2["stopped"] == 1 and "C9USDT" not in L2["shorts"] and L2["shorts"]["C8USDT"]["qty"] == -62.5
    assert L2["equity"] == pytest.approx(L["equity"] - 62.5 * 60 - 62.5 * 160 * 0.0015 - 125 + 62.5)
    s = cb.status()
    assert s["tier"] == "MOONSHOT" and len(s["positions"]) == 5 and s["stops"][0]["price"] == 160.0


def test_the_gate_is_asked_only_on_the_renewal_day(feed):
    cb.tick(START)
    feed.btc = (1.0, 2.0)
    cb.tick(START + 86_400)  # the other part is due: it stays in cash
    L = ledger()
    assert sorted(len(p[0]["lots"]) for p in L["parts"].values()) == [0, 6] and L["gate"]["open"] is False
    cb.tick(START + 2 * 86_400)
    L = ledger()
    assert not L["positions"] and not L["shorts"] and L["equity"] == pytest.approx(100_000 - 2 * 50_000 * 0.0015)


def test_a_failed_read_changes_nothing_and_a_dead_coin_is_closed(feed):
    cb.tick(START)
    before, feed.px = ledger(), {k: v for k, v in feed.px.items() if k != "C0USDT"}
    cb.tick(START + 3_600)  # it still trades and has no price
    after = ledger()
    assert "no price for C0USDT" in after["error"] and after["parts"] == before["parts"] and after["seen"] == before["seen"]
    feed.listed = feed.listed[1:]
    cb.tick(START + 7_200)
    assert ledger()["error"] is None and "C0USDT" not in ledger()["positions"]


def test_a_missed_day_is_renewed_late_and_a_year_without_versions_stops(feed):
    cb.tick(START)
    cb.tick(START + 3 * 86_400)
    assert len(ledger()["parts"]) == 2
    cb.tick(START + 400 * 86_400)
    assert "no versions chosen for 2028" in ledger()["error"]

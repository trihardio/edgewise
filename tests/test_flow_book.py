"""Crypto flow book on paper (forwardtest/flow_book.py), copied from scripts/research/round17."""
import sys

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb

R17 = bot.ROOT / "scripts/research/round17"
T0 = 1_797_897_600.0 + 300  # 2026-12-22 00:05 UTC


@pytest.fixture
def panel():
    rng, days = np.random.default_rng(3), pd.date_range("2026-08-01", periods=90, freq="D", tz="UTC")
    syms = ["BTCUSDT", "ETHUSDT"] + [f"C{i}USDT" for i in range(98)]
    f = lambda x: pd.DataFrame(x, days, syms)
    close = f(100 * np.exp(np.cumsum(rng.normal(0, 0.04, (90, 100)), axis=0)))
    qv = f(np.exp(rng.normal(np.linspace(20, 14, 100), 0.4, (90, 100))))
    close.iloc[:70, 5] = np.nan                     # a coin too young to trade
    return {"close": close, "qv": qv, "taker": f(rng.normal(0.5, 0.03, (90, 100))), "fund": f(rng.normal(1e-4, 3e-4, (90, 100)))}


def test_weights_are_the_research_books(panel):
    sys.path.insert(0, str(R17))
    try:
        import audit_book
        import book
    finally:
        sys.path.remove(str(R17))
    P = {k: v.rename(columns=lambda s: f"binance:{s}") for k, v in panel.items()}
    P |= {"open": P["close"], "high": P["close"] * 1.01, "low": P["close"] * 0.99}
    B = book.Book.__new__(book.Book)
    B.P, B.F = P, book.E.features(P)[0]
    B.med = P["qv"].rolling(30, min_periods=15).median()
    want = audit_book.ens(B)                        # the research shifts one day: row d trades at d's open
    mine = fb.weights(**{k: panel[k] for k in ("close", "qv", "taker", "fund")}).shift(1).fillna(0)
    assert want.abs().sum(axis=1).iloc[-1] > 0.3    # not an empty book (random scores partly cancel across tranches)
    np.testing.assert_allclose(mine.to_numpy(), want.to_numpy(), atol=1e-12)
    assert (mine["C3USDT"].iloc[:-20] == 0).all()   # column 5: under 30 days old until the end


def test_weights_use_closed_days_only(panel):
    full = fb.weights(**panel)
    for n in (60, 75, 89):
        cut = fb.weights(**{k: v.iloc[:n] for k, v in panel.items()})
        np.testing.assert_allclose(cut.iloc[-1], full.iloc[n - 1], atol=1e-12)


def ledger(**kw):
    return {**fb.BLANK, "positions": {}, "coins": {}, "days": [], **kw}


def test_money_adds_up():
    L = ledger()
    fb.rebalance(L, pd.Series({"BTCUSDT": 0.5, "XUSDT": -0.5}), {"BTCUSDT": 100.0, "XUSDT": 10.0}, {}, T0)
    cost0 = 50_000 * 0.0007 + 50_000 * 0.0015
    assert L["equity"] == pytest.approx(100_000 - cost0)
    assert L["positions"]["XUSDT"]["qty"] == pytest.approx(-5_000)
    ms = lambda t: int(t * 1000)
    stamps = {"XUSDT": [{"fundingTime": ms(T0 - 300), "fundingRate": "0.5", "markPrice": "10"},     # before the entry
                        {"fundingTime": ms(T0 + 28_500), "fundingRate": "0.001", "markPrice": "9"}]}
    fb.rebalance(L, pd.Series(dtype=float), {"BTCUSDT": 110.0, "XUSDT": 9.0}, stamps, T0 + 86_400)
    gain = 500 * 10 + 5_000 * 1
    funding = 5_000 * 9 * 0.001                                          # a short receives a positive rate
    cost1 = 55_000 * 0.0007 + 45_000 * 0.0015
    assert L["equity"] == pytest.approx(100_000 - cost0 + gain + funding - cost1)
    assert L["positions"] == {} and L["days"][-1]["funding"] == pytest.approx(funding)
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - fb.EQUITY0)


def test_a_cut_off_price_list_is_an_error_and_not_a_mass_delisting(monkeypatch):
    monkeypatch.setattr(fb, "MIN_LISTED", 200)
    monkeypatch.setattr(fb, "_get", lambda url: [{"symbol": "BTCUSDT", "price": "1"}])
    with pytest.raises(RuntimeError, match="only 1 prices"):
        fb.prices()


def test_a_delisted_coin_closes_at_its_last_price():
    L = ledger()
    fb.rebalance(L, pd.Series({"DEADUSDT": 0.5}), {"DEADUSDT": 1.0}, {}, T0)
    before = L["equity"]
    fb.rebalance(L, pd.Series({"DEADUSDT": 0.5}), {}, {}, T0 + 86_400)
    assert L["positions"] == {} and L["equity"] == pytest.approx(before - 50_000 * 0.0015)


def test_the_drawdown_limit_closes_the_book_for_good():
    L = ledger()
    fb.rebalance(L, pd.Series({"XUSDT": 0.5}), {"XUSDT": 10.0}, {}, T0)
    fb.rebalance(L, pd.Series({"XUSDT": 0.5}), {"XUSDT": 6.0}, {}, T0 + 86_400)   # -20% on the account, the limit is 15%
    assert L["killed"] and L["positions"] == {}
    assert not fb.due(L, T0 + 3 * 86_400)


def test_one_rebalance_a_day_and_a_failed_read_changes_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(fb, "target", lambda now: pd.Series({"XUSDT": 0.5}))
    monkeypatch.setattr(fb, "prices", lambda: {"XUSDT": 10.0})
    monkeypatch.setattr(fb, "paid", lambda held, since, now: {})
    fb.tick(T0)
    fb.tick(T0 + 3_600)
    assert len(bot._read(fb.FILE, {})["days"]) == 1

    def broken(held, since, now):
        raise OSError("down")

    monkeypatch.setattr(fb, "paid", broken)
    fb.tick(T0 + 86_400)
    L = bot._read(fb.FILE, {})
    assert len(L["days"]) == 1 and "down" in L["error"] and L["positions"]["XUSDT"]["qty"] == pytest.approx(5_000)
    assert fb.status()["state"] == "running"


def test_funding_is_read_in_pages_for_every_held_coin(monkeypatch):
    rows = [{"symbol": f"C{i % 700}", "fundingTime": int(T0 * 1000) + (i // 700) * 28_800_000 + 1} for i in range(2100)]
    monkeypatch.setattr(fb, "_get", lambda url, startTime, endTime, limit:
                        [r for r in rows if startTime <= r["fundingTime"] <= endTime][:limit])
    got = fb.paid(["C0", "C699", "GONE"], T0, T0 + 86_400)
    assert [len(got[s]) for s in ("C0", "C699", "GONE")] == [3, 3, 0]
    assert fb.paid([], T0, T0 + 86_400) == {}
    monkeypatch.setattr(fb, "_get", lambda url, **k: [])
    with pytest.raises(RuntimeError, match="no funding"):
        fb.paid(["C0"], T0, T0 + 86_400)


def test_a_dead_coin_stays_in_cash_and_a_short_price_list_stops_the_day(monkeypatch):
    monkeypatch.setattr(fb, "coins", lambda: ["BTCUSDT", "ETHUSDT"])
    px = {"BTCUSDT": 100.0}
    fb.priced(["BTCUSDT", "LYNUSDT"], px)  # delisted, but last week's average still holds it
    L = {"equity": 1000.0, "positions": {}, "coins": {}}
    fb.trade_to(L, pd.Series({"BTCUSDT": 0.5, "LYNUSDT": -0.1}), px)
    assert set(L["positions"]) == {"BTCUSDT"}
    with pytest.raises(RuntimeError, match="no price for ETHUSDT"):
        fb.priced(["BTCUSDT", "ETHUSDT"], px)

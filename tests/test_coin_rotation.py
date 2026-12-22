"""Strongest-coin rotation on paper (forwardtest/coin_rotation.py) against the lab's weights in round19/trend."""
import json

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import coin_rotation as cr
from edgewise.screener import crypto

DAY = 86_400.0
T0 = 1_797_897_600.0 + 180  # 2026-12-22 00:03 UTC
ROT, JOINT = cr.ROTATION["file"], cr.JOINT["file"]
FIX = dict(np.load(bot.ROOT / "tests/fixtures/round19/coin_rotation.npz"))
LAST = pd.Timestamp(str(FIX["last"]), tz="UTC")


def test_the_labs_weights_come_out_again():
    """12 days of 2026, in and out of the market, on every Binance spot pair, dead ones included."""
    days = pd.date_range(end=LAST, periods=len(FIX["close"]))
    close, qv = (pd.DataFrame(FIX[k], days, FIX["cols"]) for k in ("close", "qv"))
    want, versions = FIX["want"], cr.PICKS["rotation"]["2026"]
    for i in range(12):
        a, b = len(days) - 12 + i - cr.DAYS + 1, len(days) - 12 + i + 1
        got = cr.rotation(close.iloc[a:b], qv.iloc[a:b], versions).iloc[-1]
        np.testing.assert_allclose(got, want[i], atol=2e-7)
    assert want.sum(axis=1).max() > 0.85 and want.sum(axis=1).min() < 0.25 and ((want > 0).sum(axis=1) > 5).any()


def test_the_labs_btc_eth_sleeve_comes_out_again():
    d = {k: pd.DataFrame(FIX[f"major_{k}"], pd.date_range(end=LAST, periods=len(FIX["major_close"])), ["BTCUSDT", "ETHUSDT"])
         for k in ("close", "high", "low")}
    np.testing.assert_allclose(cr.trend(d, cr.PICKS["trend"]["2026"]).tail(12), FIX["want_trend"], atol=1e-6)
    # 1e-6: the prices are 32-bit, and their logarithm differs in the last digit between processors (6e-8 on Linux)
    don = cr._state({k: v.tail(60) for k, v in d.items()}, "don", 20)
    assert set(np.unique(don)) <= {-1.0, 0.0, 1.0}


def test_the_joint_account_never_goes_over_1x_and_shorts_the_perp():
    w = cr.joint(pd.Series({"SOLUSDT": 0.6, "BTCUSDT": 0.2}), pd.Series({"BTCUSDT": 0.5, "ETHUSDT": -0.3}))
    assert w.abs().sum() == pytest.approx(1) and set(w.index) == {"SOLUSDT", "BTCUSDT", "ETHUSDT.P"}
    assert w["BTCUSDT"] == pytest.approx(0.7 / 1.6) and w["ETHUSDT.P"] == pytest.approx(-0.3 / 1.6)
    assert cr.joint(pd.Series({"SOLUSDT": 0.2}), pd.Series({"BTCUSDT": 0.5, "ETHUSDT": 0.0})).to_dict() == {"SOLUSDT": 0.2, "BTCUSDT": 0.5}


def test_a_pair_that_comes_back_after_a_gap_is_a_new_coin():
    days = [pd.Timestamp("2026-12-01", tz="UTC") + pd.Timedelta(days=i) for i in (0, 1, 3, 8, 9)]
    close, _ = cr.frames(pd.DataFrame({"sym": "LUNAUSDT", "day": days, "close": 1.0, "qv": 1.0}))
    assert close.notna().sum().to_dict() == {"LUNAUSDT": 3, "LUNAUSDT#1": 2}


def test_the_versions_change_with_the_year_and_no_versions_is_an_error():
    assert cr.picks(T0)[0] == cr.PICKS["rotation"]["2026"] != cr.PICKS["rotation"]["2027"] == cr.picks(T0 + 11 * DAY)[0]
    assert all(len(cr.PICKS[k][y]) == 20 for k in ("rotation", "trend") for y in ("2026", "2027"))
    longest = max(max(np.atleast_1d(cr.LBS[v["lb"]])) + v["H"] for y in cr.PICKS["rotation"].values() for v in y)
    assert longest < cr.DAYS
    with pytest.raises(RuntimeError, match="no versions chosen for 2028"):
        cr.picks(T0 + 400 * DAY)


@pytest.fixture
def paper(tmp_path, monkeypatch):
    """The real tick() on a made-up Binance: everything rises and HOTUSDT rises most, unless the test turns the market round."""
    alts = [f"C{i}USDT" for i in range(250)]
    world = {"up": 1.0, "status": {}, "price": {}, "rate": 0.001, "asked": [], "fail": None}

    def close(sym, day):
        speed = 0.03 if sym == "HOTUSDT" else 0.004 + 0.00001 * (sum(map(ord, sym)) % 7)
        return 100 * np.exp(world["up"] * speed * (day - T0 // DAY) + 0.002 * (-1) ** day)

    def get(url, **q):
        path = url.rsplit("/", 1)[1]
        world["asked"].append(path)
        if path == "exchangeInfo":
            return {"symbols": [{"symbol": s, "baseAsset": s[:-4], "quoteAsset": "USDT", "status": world["status"].get(s, "TRADING")}
                                for s in ("BTCUSDT", "ETHUSDT", "HOTUSDT", "USDCUSDT", *alts)]}
        if path == "price":
            return [{"symbol": s, "price": str(world["price"].get(s, 100.0))} for s in ("BTCUSDT", "ETHUSDT", "HOTUSDT", *alts)]
        if path == "fundingRate":
            return [{"symbol": q["symbol"], "fundingTime": q["startTime"] + 3_600_000, "fundingRate": str(world["rate"]), "markPrice": "100"}]
        if q["symbol"] == world["fail"]:
            raise OSError("down")
        today, sym = int(world["now"] // DAY), q["symbol"]
        qv = {"BTCUSDT": 9e8, "ETHUSDT": 8e8, "HOTUSDT": 7e8}.get(sym, 1e7 + sum(map(ord, sym)))
        bars = [(d, close(sym, d)) for d in range(today - q["limit"] + 1, today + 1)]
        return [[int(d * DAY * 1000), str(c), str(c * 1.001), str(c * 0.999), str(c), "1", 0, str(qv)] for d, c in bars]

    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(cr, "CACHE", tmp_path / "cache")
    for m in (cr, cr.fb, crypto):
        monkeypatch.setattr(m, "_get", get)

    def go(now):
        world["now"] = now
        world["asked"].clear()
        cr.tick(now)
        return bot._read(ROT, {}), bot._read(JOINT, {})
    world["go"] = go
    return world


def test_both_accounts_trade_once_a_day_and_spot_pays_no_funding(paper):
    rot, both = paper["go"](T0)
    assert rot["error"] is None is both["error"]
    assert max(rot["positions"], key=lambda s: rot["positions"][s]["weight"]) == "HOTUSDT"
    assert both["days"][0]["gross"] <= 1.0001 and both["positions"]["BTCUSDT"]["qty"] > 0
    traded = sum(p["qty"] * 100 * cr.side_cost(s) for s, p in rot["positions"].items())
    assert rot["equity"] == pytest.approx(100_000 - traded)
    assert [cr.side_cost(s) for s in ("HOTUSDT", "BTCUSDT", "BTCUSDT.P")] == pytest.approx([0.002, 0.0012, 0.0012])
    paper["go"](T0 + 3_600)
    assert paper["asked"] == []                                                # once a day
    paper["price"] = {"HOTUSDT": 110.0}
    rot2, _ = paper["go"](T0 + DAY)
    held = rot["positions"]["HOTUSDT"]["qty"]
    assert rot2["days"][1]["price"] == pytest.approx(held * 10, abs=0.01) and rot2["days"][1]["funding"] == 0
    assert "fundingRate" not in paper["asked"]
    assert [s["tier"] for s in cr.status()] == ["MOONSHOT"] * 2 and cr.status()[0]["positions"][0]["symbol"] == "BINANCE:HOTUSDT"


def test_a_falling_market_is_cash_and_the_joint_short_is_a_perp_that_gets_funding(paper, monkeypatch):
    monkeypatch.setitem(cr.PICKS["trend"], "2026", [{"kind": "ma", "ns": "50", "short": 1, "coins": "both", "tgt": 0, "step": ""}])
    paper["up"] = -1.0
    rot, both = paper["go"](T0)
    assert rot["positions"] == {} and rot["equity"] == 100_000 and rot["last"] == T0
    assert set(both["positions"]) == {"BTCUSDT.P", "ETHUSDT.P"} and both["days"][0]["net"] == pytest.approx(-1, abs=1e-3)
    _, both = paper["go"](T0 + DAY)
    assert both["days"][1]["funding"] == pytest.approx(100, abs=0.5)           # 0.1% on a 100,000 short
    assert {p["symbol"] for p in cr.status()[1]["positions"]} == {"BINANCE:BTCUSDT.P", "BINANCE:ETHUSDT.P"}


def test_a_delisted_coin_leaves_two_percent_worse_and_the_halt_closes_everything(paper):
    rot, _ = paper["go"](T0)
    held = rot["positions"]["HOTUSDT"]["qty"] * 100
    paper["status"] = {"HOTUSDT": "BREAK"}
    rot2, _ = paper["go"](T0 + DAY)
    assert "HOTUSDT" not in rot2["positions"] and rot2["days"][1]["cost"] >= held * 0.022 * 0.999
    bot._write(ROT, rot2 | {"peak": 300_000.0})
    rot3, both = paper["go"](T0 + 2 * DAY)
    assert rot3["killed"] and rot3["positions"] == {} and not both["killed"]
    assert cr.status()[0]["state"] == "killed"


def test_a_failed_read_changes_nothing_and_the_next_try_asks_only_for_what_is_missing(paper):
    before = paper["go"](T0)
    paper["fail"] = "C7USDT"
    after = paper["go"](T0 + DAY)
    for a, b in zip(after, before, strict=True):
        assert "1 of 253" in a["error"] and a["next_try"] == T0 + DAY + cr.fb.RETRY
        assert a | {"error": None, "next_try": 0.0} == b
    paper["fail"] = None
    rot, _ = paper["go"](T0 + DAY + cr.fb.RETRY)
    assert rot["error"] is None and len(rot["days"]) == 2
    assert paper["asked"].count("klines") == 3                                 # the one coin, and BTC and ETH's long history
    assert json.dumps(rot)                                                     # plain numbers only

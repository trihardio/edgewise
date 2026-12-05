"""Coin analysis (Brief → Coin analysis) and the average-down route: symbol checks, period maths, fixed-rule summary."""
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data.market import DataError
from edgewise.portfolio import average_down as ad
from edgewise.research import coin


def _bars(n: int = 400) -> pd.DataFrame:
    close = np.linspace(100.0, 200.0, n)  # a straight rise: every period's change is known
    return pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6},
                        index=pd.date_range("2025-01-01", periods=n, freq="D", tz="UTC"))


def test_symbol_must_be_a_binance_or_bybit_coin():
    assert coin.key_of("binance:solusdt") == "BINANCE:SOLUSDT" and coin.key_of("BYBIT:BTCUSDT.P") == "BYBIT:BTCUSDT.P"
    for bad in ("IDX:BBRI", "SOLUSDT", "BINANCE:../x", ""):
        with pytest.raises(DataError):
            coin.key_of(bad)


def test_performance_reads_closed_bars_by_count():
    df = _bars()
    p = coin.performance(df)
    week = next(r for r in p["rows"] if r["period"] == "1W")
    assert week["change_pct"] == pytest.approx(100 * (df.close.iloc[-1] / df.close.iloc[-8] - 1))
    assert week["high"] == df.high.iloc[-7:].max() and week["low"] == df.low.iloc[-7:].min()
    assert p["from_52w_high_pct"] == pytest.approx(100 * (200 / 201 - 1))
    assert [r["period"] for r in coin.performance(_bars(100))["rows"]] == ["1W", "1M", "3M"]  # a new coin: short periods only


def test_summary_is_fixed_rules_and_says_no_plan_without_a_graded_setup():
    out = {"performance": coin.performance(_bars()), "pack": None,
           "setups": {"min_grade": "C", "strategies": [{"name": "X", "fired": False}], "plans": [], "retired": 9},
           "derivatives": {"funding_7d_pct_8h": 0.05, "funding_rank_180": 95.0, "funding_yearly_pct": 54.75},
           "market": {"btc_above_200d": False, "btc_above_50d": False},
           "concepts": {"headline": "3 of 28 ideas read true.", "warnings": ["Fibonacci reads true, but it failed."]}}
    s = coin.summary(out)
    assert s["do"].startswith("No trade plan") and "9 others were retired" in s["do"]
    assert any("Funding is in its top 10%" in w for w in s["wrong"]) and any("Bitcoin is below" in w for w in s["wrong"])
    assert "Fibonacci reads true, but it failed." in s["wrong"]
    assert [i["title"] for i in s["insights"]] == ["Where price is", "Bitcoin", "Funding", "Ideas in play"]
    out["setups"]["plans"] = [{"strategy": {"name": "X", "grade": "B"}, "side": "short", "entry": 100.0, "stop": 110.0,
                               "target": 80.0, "rr": 2.0}]
    assert "short" in coin.summary(out)["do"] and "2.0R" in coin.summary(out)["do"]


def test_coin_route_refuses_a_stock_and_serves_a_build(monkeypatch, tmp_path):
    c = TestClient(api.app)
    assert c.get("/api/coin/analysis", params={"symbol": "IDX:BBRI"}).status_code == 422
    monkeypatch.setattr(coin, "OUT", tmp_path)
    monkeypatch.setattr(coin, "build", lambda s: {"symbol": s, "summary": {"bias": "x"}})
    api._coin_hits.clear()
    r = c.get("/api/coin/analysis", params={"symbol": "binance:solusdt"})
    assert r.status_code == 200 and r.json()["symbol"] == "BINANCE:SOLUSDT"


def test_avgdown_route_passes_the_position_through_and_never_guesses_it(monkeypatch):
    c = TestClient(api.app)
    assert c.get("/api/avgdown", params={"symbol": "IDX:BBRI", "avg": 4000}).status_code == 422  # no size given
    seen = {}

    def fake(symbol, avg, shares, **kw):
        seen.update(symbol=symbol, avg=avg, shares=shares, **kw)
        return {"move": "hold"}

    monkeypatch.setattr(ad, "build", fake)
    r = c.get("/api/avgdown", params={"symbol": "IDX:BBRI", "avg": 4000, "lots": 10, "cancel": 3500,
                                      "stages": ["50@3600"], "targets": [4200]})
    assert r.status_code == 200 and r.json() == {"move": "hold"}
    assert seen["shares"] == 1000 and seen["cancel"] == 3500 and seen["targets"] == [4200]  # 10 IDX lots = 1,000 shares
    assert len(seen["stages"]) == 1

    def bad(*a, **k):
        raise ValueError("Average price must be a positive number.")

    monkeypatch.setattr(ad, "build", bad)
    r = c.get("/api/avgdown", params={"symbol": "IDX:BBRI", "avg": -1, "lots": 1})
    assert r.status_code == 422 and "positive" in r.text


def test_analysis_builds_run_one_at_a_time_and_a_waiting_request_reuses_the_build(monkeypatch, tmp_path):
    """Three builds at once starved every other route for about four minutes (2026-12-05)."""
    import threading
    import time

    running, peak, built = [], [], []

    def slow(sym):
        running.append(sym)
        peak.append(len(running))
        time.sleep(0.05)
        running.remove(sym)
        built.append(sym)
        return {"symbol": sym}

    monkeypatch.setattr(coin, "OUT", tmp_path)
    monkeypatch.setattr(coin, "build", slow)
    api._coin_hits.clear()
    c = TestClient(api.app)
    syms = ["BINANCE:SOLUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT", "BINANCE:BTCUSDT"]
    got = []
    ts = [threading.Thread(target=lambda s=s: got.append(c.get("/api/coin/analysis", params={"symbol": s}).json()["symbol"]))
          for s in syms]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert max(peak) == 1 and sorted(got) == sorted(syms)
    assert sorted(built) == sorted(set(syms))  # the second SOL request waited, then read the first one's build
    c.get("/api/coin/analysis", params={"symbol": "BINANCE:SOLUSDT", "refresh": 1})
    assert built.count("BINANCE:SOLUSDT") == 2  # refresh still rebuilds

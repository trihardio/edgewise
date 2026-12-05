import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.research import pack
from edgewise.ta.cost_distribution import position_cost

CFG = {"idx": {"lot_size": 100, "tick_size_bands": [{"below": 200, "tick": 1}, {"below": 500, "tick": 2},
                                                     {"below": 2000, "tick": 5}, {"below": None, "tick": 25}]}}


def daily(closes, vol=1000.0):
    idx = pd.date_range("2026-01-01", periods=len(closes), freq="1D", tz="UTC")
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"open": c, "high": c + 2, "low": c - 2, "close": c, "volume": vol})


def test_cost_distribution_keeps_every_share_and_follows_trading():
    flat = daily([100.0] * 30, vol=1e6)
    r = position_cost(flat, shares=1e7)
    assert sum(row["shares"] for row in r["rows"]) == pytest.approx(1e7)  # turnover moves shares, never makes them
    assert r["average"] == pytest.approx(100.0, abs=0.1) and r["low"] >= 98 and r["high"] <= 102
    moved = daily([100.0] * 10 + [200.0] * 40, vol=5e6)  # heavy trading at 200 pulls the cost up
    m = position_cost(moved, shares=1e7)
    assert 190 < m["average"] < 200 and 40 < m["profit_ratio"] < 60  # bought across 198-202, close 200: half in profit
    assert position_cost(flat, shares=0) is None


def test_flow_tick_rule_and_tiers():
    t = pd.date_range("2026-11-23 09:00", periods=10, freq="1min", tz="Asia/Jakarta")
    close = [100, 101, 101, 100, 102, 102, 101, 103, 104, 104]
    vol = [10, 10, 10, 10, 1000, 10, 10, 10, 10, 10]
    m = pd.DataFrame({"close": close, "volume": vol}, index=t, dtype=float)
    m["value"] = m["close"] * m["volume"]
    f = pack.flow(m)
    day = f["sessions"][0]["tiers"]
    assert f["method"] == "tick" and f["positive_sessions"] == 1
    assert day["large"]["in"] == pytest.approx(102_000.0)  # the one big minute closed up
    # the flat minute after a down-tick keeps selling; the first minute has no previous trade and counts nowhere
    total_in = sum(v["in"] for v in day.values())
    total_out = sum(v["out"] for v in day.values())
    assert total_out == pytest.approx(100 * 10 + 101 * 10) and total_in + total_out == pytest.approx(
        float(m["value"].iloc[1:].sum()))


def test_flow_uses_taker_split_when_present():
    t = pd.date_range("2026-11-23", periods=4, freq="1min", tz="UTC")
    m = pd.DataFrame({"close": 1.0, "volume": 1.0, "value": [100.0, 100.0, 100.0, 100.0],
                      "buy": [70.0, 70.0, 30.0, 30.0]}, index=t)
    f = pack.flow(m)
    assert f["method"] == "taker" and f["sessions"][0]["net"] == pytest.approx(0.0)


def test_compute_report_shape_and_rules():
    rng = np.random.default_rng(1)
    closes = list(np.linspace(300, 500, 120) + rng.normal(0, 3, 120)) + [470.0] * 20 + [490.0, 520.0]
    d = daily(closes)
    d.iloc[-1, d.columns.get_loc("volume")] = 3000.0
    x = pack.Inputs(daily=d, minutes=None, shares=1e6, currency="IDR")
    p = pack.compute("IDX:TEST", x, CFG, built_at="t")
    pr = p["price"]
    assert pr["rvol"] == pytest.approx(3000 / ((19 * 1000 + 3000) / 20))  # 20-session average includes today
    assert p["range"]["high"] == pytest.approx(float(d["high"].iloc[-126:-1].max()))  # range excludes today
    prices = [lv["price"] for lv in p["levels"]]
    assert prices == sorted(prices, reverse=True)
    bands = CFG["idx"]["tick_size_bands"]
    assert all(lv["price"] % pack.idx_tick(lv["price"], bands) == 0 for lv in p["levels"]
               if lv["key"].startswith("target"))  # targets sit on IDX's price grid
    v = p["verdict"]
    assert 0 <= v["score"] <= 10 and v["risk_line"] == next(lv["price"] for lv in p["levels"]
                                                             if lv["key"] == "support2")
    assert len(p["scenarios"]) == 3 and p["flow"] is None and p["cost"]["window"] == 125


def test_no_volume_market_drops_volume_and_scores_what_exists():
    d = daily(list(np.linspace(1.05, 1.10, 140)), vol=0.0)  # Yahoo's FX bars: volume 0
    d["high"], d["low"] = d["close"] * 1.0001, d["close"] * 0.9999  # a steady climb: each close is a new high
    p = pack.compute("FX:EURUSD", pack.Inputs(daily=d, minutes=None, shares=None, currency="USD"), CFG, built_at="t")
    v = p["verdict"]
    assert p["market"] == "forex" and p["price"]["rvol"] is None and p["price"]["value"] is None
    assert [r["factor"] for r in v["matrix"]] == ["Structure", "Momentum"] and v["score"] == 10  # 4 of 4 points
    assert not any("RVOL" in c or "flow" in c for c in v["confirm"])
    assert "RVOL" not in p["scenarios"][0]["trigger"] and p["scenarios"][0]["route"].endswith(".")
    assert "1.09975" in v["conclusion"]  # FX prices keep 5 decimals, not cents


def test_futures_flow_is_in_contracts():
    d = daily(list(np.linspace(3000, 3600, 140)), vol=200_000.0)
    t = pd.date_range("2026-11-23 09:00", periods=6, freq="1min", tz="America/New_York")
    m = pd.DataFrame({"close": [1, 2, 3, 4, 5, 6], "volume": 10.0, "value": 10.0}, index=t, dtype=float)
    x = pack.Inputs(daily=d, minutes=m, shares=None, currency="USD", flow_unit="contracts")
    p = pack.compute("COMEX:GC1!", x, CFG, built_at="t")
    row = next(r for r in p["verdict"]["matrix"] if r["factor"] == "Large-tier flow")
    assert p["flow"]["unit"] == "contracts" and "contracts" in row["evidence"] and "$" not in row["evidence"]
    assert p["cost"] is None and "coverage_pct" not in p["flow"]


def test_coin_names():
    assert pack._coin("BTCUSDT") == ("BTC", 1) and pack._coin("1000PEPEUSDT") == ("PEPE", 1000)


def test_route_serves_the_saved_pack(tmp_path, monkeypatch):
    monkeypatch.setattr(pack, "PACKS", tmp_path)
    monkeypatch.setattr(pack, "build", lambda s: {"symbol": s, "verdict": {"score": 8}})
    c = TestClient(api.app)
    r = c.get("/api/research/pack", params={"symbol": "IDX:AYAM"})
    assert r.status_code == 200 and r.json()["verdict"]["score"] == 8 and (tmp_path / "IDX-AYAM.json").exists()
    assert c.get("/api/research/pack", params={"symbol": "SYNTH:demo"}).status_code == 422
    assert c.get("/api/research/pack", params={"symbol": "../etc"}).status_code == 422


def test_no_support_under_the_price_is_said_in_words():
    """A close at a new 6-month low has no support mapped under it: the retest case says so, never "n/a"."""
    d = daily([*np.linspace(500, 310, 139), 300.0])  # the last close is under every earlier low
    p = pack.compute("IDX:TEST", pack.Inputs(daily=d, minutes=None, shares=None, currency="IDR"), CFG, built_at="t")
    assert not any(lv["key"].startswith("support") for lv in p["levels"])
    text = " ".join(f"{s['trigger']} {s['route']} {s['risk']}" for s in p["scenarios"])
    assert len(p["scenarios"]) == 3 and "n/a" not in text and "below support" not in text
    assert "No support is mapped" in p["scenarios"][1]["trigger"]
    assert "already under the 6-month low" in p["scenarios"][2]["trigger"]  # 300 is under 308: nothing left to break
    assert p["verdict"]["rule"].startswith("No support is mapped") and p["verdict"]["risk_line"] is None

"""Gamma scalping (quant/gamma.py, api/lab_gamma.py): Black-Scholes against closed forms, the hedge's band, the
1/2 Gamma dS^2 expansion against full repricing, the studies, and the routes' shapes. No network."""

from __future__ import annotations

import math
from datetime import date

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from edgewise.api import lab_gamma
from edgewise.quant import gamma as G
from edgewise.quant.gex import gamma as gex_gamma


def _n(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _call(s: float, k: float, t: float, v: float) -> float:
    """Closed-form Black-Scholes call with r = q = 0, written out independently of the module."""
    d1 = (math.log(s / k) + 0.5 * v * v * t) / (v * math.sqrt(t))
    return s * _n(d1) - k * _n(d1 - v * math.sqrt(t))


def _path(n: int, iv: float = 0.4, seed: int = 7, s0: float = 100.0) -> np.ndarray:
    """A geometric Brownian path over one session (1/252 of a year) in n steps."""
    z = np.random.default_rng(seed).standard_normal(n)
    dt = 1 / G.YEAR / n
    return s0 * np.exp(np.concatenate([[0.0], np.cumsum(iv * math.sqrt(dt) * z - 0.5 * iv * iv * dt)]))


# ── Black-Scholes ──

def test_atm_call_known_value():
    # S = K = 100, sigma 20%, one year, r = 0: C = 100 (2 N(0.1) - 1) = 7.965567...
    g = G.bs(100.0, 100.0, 1.0, 0.2)
    assert float(g["call"]) == pytest.approx(7.965567455, abs=1e-8)
    assert float(g["put"]) == pytest.approx(7.965567455, abs=1e-8)


@pytest.mark.parametrize(("s", "k", "t", "v"), [(100, 110, 0.5, 0.25), (138.81, 140, 27 / 365, 0.631), (50, 40, 0.1, 0.8)])
def test_price_matches_closed_form_and_put_call_parity(s, k, t, v):
    g = G.bs(s, k, t, v)
    assert float(g["call"]) == pytest.approx(_call(s, k, t, v), rel=1e-10)
    assert float(g["call"] - g["put"]) == pytest.approx(s - k, abs=1e-9)  # parity with r = q = 0


def test_greeks_match_finite_differences():
    s, k, t, v, h = 100.0, 105.0, 0.3, 0.35, 1e-3
    g = G.bs(s, k, t, v)
    assert float(g["call_delta"]) == pytest.approx((_call(s + h, k, t, v) - _call(s - h, k, t, v)) / (2 * h), rel=1e-6)
    assert float(g["gamma"]) == pytest.approx((_call(s + h, k, t, v) - 2 * _call(s, k, t, v) + _call(s - h, k, t, v)) / h**2, rel=1e-4)
    assert float(g["theta"]) == pytest.approx(-(_call(s, k, t + 1e-6, v) - _call(s, k, t - 1e-6, v)) / 2e-6, rel=1e-5)
    assert float(g["put_delta"]) == pytest.approx(float(g["call_delta"]) - 1)
    assert float(g["gamma"]) == pytest.approx(float(gex_gamma(s, np.array(k), np.array(t), np.array(v))[()]))


def test_gamma_scales_with_one_over_root_time():
    t = np.array([1, 4, 16]) / G.YEAR
    g = G.bs(100.0, 100.0, t, 0.4)["gamma"]
    assert g[0] / g[1] == pytest.approx(2.0, rel=1e-3)
    assert g[1] / g[2] == pytest.approx(2.0, rel=2e-3)


def test_theta_equals_minus_half_sigma_squared_s_squared_gamma():
    g = G.bs(120.0, 100.0, 0.2, 0.5)
    assert float(g["theta"]) == pytest.approx(-0.5 * 0.25 * 120**2 * float(g["gamma"]), rel=1e-12)


def test_straddle_at_expiry_is_the_payoff():
    v, d, g, th = G.straddle(np.array([90.0, 100.0, 110.0]), 100.0, 0.0, 0.4)
    assert v.tolist() == [10.0, 0.0, 10.0]
    assert d.tolist() == [-1.0, 0.0, 1.0]
    assert g.tolist() == [0.0, 0.0, 0.0] and th.tolist() == [0.0, 0.0, 0.0]


# ── the hedge ──

def test_expansion_converges_to_exact_repricing():
    fine = _path(23400)
    errors = []
    for n in (39, 390, 3900):
        spot = fine[:: 23400 // n]
        r = G.scalp(spot, np.linspace(0, 1, n + 1), 5, 0.4, band=0.0)
        assert r["band_pnl"] == pytest.approx(0.0, abs=1e-9)  # hedged at every step: no delta left open
        errors.append(abs(r["error"]))
    assert errors[0] > errors[1] > errors[2]
    assert errors[2] < 0.01 * abs(r["gamma"])


def test_no_rebalance_inside_the_band():
    spot = 100 + 0.01 * np.sin(np.linspace(0, 6, 391))  # a cent of wiggle: the 30d straddle's delta moves ~0.0005
    r = G.scalp(spot, np.linspace(0, 1, 391), 30, 0.4, band=G.BANDS["tight"])
    assert r["rebalances"] == 0 and r["shares_traded"] == pytest.approx(abs(r["delta"][0]) * 1000)


def test_band_rule_holds_at_every_step():
    spot = _path(390, iv=0.6, seed=3)
    r = G.scalp(spot, np.linspace(0, 1, 391), 10, 0.6, band=G.BANDS["standard"])
    d, h, rebal = r["delta"], r["hedge"], r["rebal"]
    assert r["rebalances"] > 0
    for i in range(1, 390):
        gap = abs(d[i] - h[i - 1])
        assert rebal[i] == (gap > 0.05)
        assert h[i] == (d[i] if rebal[i] else h[i - 1])
    assert not rebal[0] and not rebal[390]  # the open is the first hedge and the close a mark, neither a rebalance
    assert (r["banks"]["banked"] > 0).all()
    tight = G.scalp(spot, np.linspace(0, 1, 391), 10, 0.6, band=G.BANDS["tight"])
    wide = G.scalp(spot, np.linspace(0, 1, 391), 10, 0.6, band=G.BANDS["wide"])
    assert tight["rebalances"] >= r["rebalances"] >= wide["rebalances"]


def test_fixture_path_is_deterministic_and_adds_up():
    spot = _path(390, seed=11)
    a = G.scalp(spot, np.linspace(0, 1, 391), 30, 0.4, 0.02, cost_per_share=0.03)
    b = G.scalp(spot, np.linspace(0, 1, 391), 30, 0.4, 0.02, cost_per_share=0.03)
    for f in ("gamma", "decay", "band_pnl", "exact", "error", "costs", "rebalances"):
        assert a[f] == b[f]
    assert a["gamma"] == pytest.approx(a["steps"]["gamma"].sum()) and a["gamma"] > 0 > a["decay"]
    assert a["net"] == pytest.approx(a["gamma"] + a["decay"])
    assert a["exact"] == pytest.approx(a["gamma"] + a["decay"] + a["band_pnl"] + a["error"])
    assert a["costs"] == pytest.approx(a["shares_traded"] * 0.03)
    assert a["exact_after_costs"] == pytest.approx(a["exact"] - a["costs"])
    assert a["premium"] == pytest.approx(float(G.straddle(spot[0], spot[0], 30 / G.YEAR, 0.4)[0]) * 1000)


def test_one_day_lane_expires_at_the_close():
    spot = _path(390, seed=5)
    r = G.scalp(spot, np.linspace(0, 1, 391), 1, 0.4, 0.0)
    payoff, hedge = abs(spot[-1] - spot[0]) * 1000, (r["hedge"][:-1] * np.diff(spot)).sum() * 1000
    assert r["exact"] == pytest.approx(payoff - r["premium"] - hedge)


def test_session_points_follow_the_clock():
    idx = pd.date_range("2026-11-27 09:30", periods=210, freq="1min", tz=G.NY)  # a half day
    bars = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": np.linspace(100, 102, 210), "volume": 1.0}, index=idx)
    bars = bars.drop(idx[100])  # a missing minute is a longer step, not a lost one
    spot, tau, times = G.session_points(bars, 60)
    assert len(spot) == len(tau) == len(times) == 210
    assert tau[0] == 0 and tau[-1] == 1 and times[0] == "09:30:00" and times[-1] == "13:00:00"
    assert np.diff(tau).max() == pytest.approx(2 / 210)


def test_delivered_moves():
    spot = np.array([100.0, 101.0, 100.0])
    m = G.delivered(spot, 98.0, 100.0, 101.0, 99.5)
    assert m["close_to_close"] == pytest.approx(math.log(100 / 98))
    assert m["parkinson"] == pytest.approx(math.log(101 / 99.5) / math.sqrt(4 * math.log(2)))
    assert m["intraday"] == pytest.approx(math.sqrt(math.log(1.01) ** 2 + math.log(100 / 101) ** 2))
    assert G.breakeven_move(0.4) == pytest.approx(0.4 / math.sqrt(252))


# ── the studies ──

def _daily(values: np.ndarray, start: str = "2014-01-01") -> pd.Series:
    return pd.Series(values, index=pd.bdate_range(start, periods=len(values), tz="UTC"))


def test_study_daily_flat_price_always_loses_and_wild_price_wins():
    n = 900
    flat = G.study_daily(_daily(np.full(n, 100.0)), _daily(np.full(n, 20.0)).tz_localize(None))
    assert flat["one_session"]["all"]["win_rate"] == 0.0 and flat["to_expiry"]["all"]["win_rate"] == 0.0
    wild = G.study_daily(_daily(100 * 1.05 ** np.tile([1, -1], n // 2)), _daily(np.full(n, 5.0)).tz_localize(None))
    assert wild["one_session"]["all"]["win_rate"] == 1.0
    one, held = flat["one_session"], flat["to_expiry"]  # windows that cross the 2016 cut are in neither half
    assert one["in_sample"]["n"] + one["out_of_sample"]["n"] == one["all"]["n"] - 1
    assert held["in_sample"]["n"] + held["out_of_sample"]["n"] == held["all"]["n"] - flat["hold"]


def test_study_sessions_uses_the_close_before():
    idx = pd.date_range("2026-12-03 09:30", periods=390, freq="1min", tz=G.NY).append(
        pd.date_range("2026-12-04 09:30", periods=390, freq="1min", tz=G.NY))
    bars = pd.DataFrame({"open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0, "volume": 1.0}, index=idx)
    vix = pd.Series([15.0, 30.0, 99.0], index=pd.to_datetime(["2026-12-02", "2026-12-03", "2026-12-04"]))
    out = G.study_sessions(bars, 60, vix, lanes=(30,))
    assert out["sessions"] == 2 and out["lanes"][0]["all"]["win_rate"] == 0.0  # flat bars: pure decay
    # 2026-12-04 must use the 12-03 close (30), never its own (99): its loss is twice the 12-03 session's (15)
    one = G.scalp(np.full(391, 100.0), np.linspace(0, 1, 391), 30, 0.15, 0.0)
    two = G.scalp(np.full(391, 100.0), np.linspace(0, 1, 391), 30, 0.30, 0.0)
    assert out["lanes"][0]["all"]["mean"] == pytest.approx(np.mean([one["exact"] / one["premium"], two["exact"] / two["premium"]]) * 100)


# ── LSE, when keyed (a stand-in module: no key, no network) ──

class _FakeLse:
    SOURCE = "LSE Data"

    def __init__(self, src: str, rows: list[dict] | None = None):
        self.src, self.rows = src, rows or []

    def bars(self, symbol, tf, start=None, end=None):
        idx = pd.date_range("2026-12-04 04:00", periods=3840, freq="15s", tz=G.NY).tz_convert("UTC")  # extended hours
        return pd.DataFrame({"open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0, "volume": 1.0}, index=idx), self.src

    def options_chain(self, underlying, max_dte=None, type=None):
        return self.rows


def test_fine_session_keeps_lse_regular_hours_and_refuses_a_fallback(monkeypatch):
    monkeypatch.setattr(G, "_lse", lambda: _FakeLse("LSE Data"))
    bars, src, sec = G.fine_session("NASDAQ:NVDA", date(2026, 12, 4))
    assert (src, sec, len(bars)) == ("LSE Data 15s", 15, 1560)  # 09:30 to 16:00 only
    monkeypatch.setattr(G, "_lse", lambda: _FakeLse("Yahoo Finance"))  # lse.bars fell back to load_ohlcv
    assert G.fine_session("NASDAQ:NVDA", date(2026, 12, 4)) is None


def test_chain_iv_reads_lse_rows(monkeypatch):
    rows = [{"strike": k, "dte": d, "iv": iv, "greeks_underlying_price": 101.0, "greeks_at": "2026-12-04 19:57"}
            for k, d, iv in [(100, 28, 0.40), (100, 28, 0.42), (105, 28, 0.38), (100, 7, 0.9)]]
    monkeypatch.setattr(G, "_lse", lambda: _FakeLse("LSE Data", rows))
    out = G.chain_iv("NVDA")
    assert out["iv"] == pytest.approx(0.41) and out["source"].startswith("LSE option chain, 28-day ATM")


# ── routes ──

@pytest.fixture
def client(monkeypatch):
    days = [date(2026, 12, 3), date(2026, 12, 4)]
    idx = pd.DatetimeIndex([]).tz_localize(G.NY)
    for d in days:
        idx = idx.append(pd.date_range(f"{d} 09:30", periods=390, freq="1min", tz=G.NY))
    px = _path(len(idx), seed=1)
    bars = pd.DataFrame({"open": px[:-1], "high": np.maximum(px[:-1], px[1:]) * 1.001, "low": np.minimum(px[:-1], px[1:]) * 0.999,
                         "close": px[1:], "volume": 1.0}, index=idx)
    daily = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": [99.0, 100.0, 101.0], "volume": 1.0},
                         index=pd.to_datetime(["2026-12-02", "2026-12-03", "2026-12-04"]).tz_localize("UTC"))
    monkeypatch.setattr(G, "minutes", lambda symbol, today: (bars, "Test 1m", 60))
    monkeypatch.setattr(G, "chain_iv", lambda key: {"iv": 0.5, "source": "test chain", "of_session": False, "note": "n"})
    monkeypatch.setattr(G, "index_iv", lambda key, day: None)
    monkeypatch.setattr(lab_gamma, "load_ohlcv", lambda *a, **k: daily)
    monkeypatch.setattr(G, "fine_session", lambda symbol, day: None)
    lab_gamma._cache.clear()
    app = FastAPI()
    app.include_router(lab_gamma.router)
    yield TestClient(app)
    lab_gamma._cache.clear()


def test_sessions_route(client):
    j = client.get("/api/lab/gamma/sessions?symbol=NVDA").json()
    assert j["sessions"] == ["2026-12-04", "2026-12-03"] and j["latest"] == "2026-12-04"
    assert j["lanes"] == list(G.LANES) and set(j["bands"]) == {"tight", "standard", "wide"}


def test_session_route_shape(client):
    r = client.get("/api/lab/gamma/session?symbol=NVDA&date=2026-12-04&band=tight")
    assert r.status_code == 200
    j = r.json()
    assert j["steps"] == 390 and len(j["times"]) == len(j["spot"]) == 391
    assert j["iv"] == {"value": 0.5, "sourced": {"iv": 0.5, "source": "test chain", "of_session": False, "note": "n"}, "override": False}
    assert j["delivered"]["close_to_close"] == pytest.approx(math.log(101 / 100))
    assert [ln["days"] for ln in j["lanes"]] == list(G.LANES)
    for ln in j["lanes"]:
        assert len(ln["field"]) == len(ln["rebal"]) == 390 and len(ln["cum"]["gamma"]) == 391
        assert ln["rebalances"] == len(ln["banks"]) and sum(ln["rebal"]) <= ln["rebalances"]
    over = client.get("/api/lab/gamma/session?symbol=NVDA&date=2026-12-04&iv=0.3").json()
    assert over["iv"]["value"] == 0.3 and over["iv"]["override"] is True


def test_session_route_errors(client):
    assert client.get("/api/lab/gamma/session?symbol=XYZ").status_code == 400
    assert client.get("/api/lab/gamma/session?band=loose").status_code == 400
    assert client.get("/api/lab/gamma/session?date=2026-12-06").status_code == 400
    assert client.get("/api/lab/gamma/session?iv=9").status_code == 422


def test_session_route_downsamples_long_sessions(monkeypatch, client):
    idx = pd.date_range("2026-12-04 09:30", periods=1560, freq="15s", tz=G.NY)
    px = _path(1560, seed=2)
    bars = pd.DataFrame({"open": px[:-1], "high": px[:-1], "low": px[:-1], "close": px[1:], "volume": 1.0}, index=idx)
    monkeypatch.setattr(G, "minutes", lambda symbol, today: (bars, "Test 15s", 15))
    j = client.get("/api/lab/gamma/session?symbol=SPY&date=2026-12-04").json()
    assert j["stride"] == 4 and len(j["spot"]) == 391 and len(j["lanes"][0]["field"]) == 390
    assert sum(len(ln["field"]) for ln in j["lanes"]) < 12000


def test_chain_iv_asks_twice_then_uses_the_last_good_reading(monkeypatch, tmp_path):
    # Yahoo's option list came back empty once on 2026-12-06 and the whole page failed; a blip must not do that
    monkeypatch.setattr(G, "_lse", lambda: None)
    monkeypatch.setattr(G, "CACHE", tmp_path)
    calls = {"n": 0}

    def flaky(key):
        calls["n"] += 1
        if calls["n"] == 1:
            raise G.DataError("Yahoo lists no option expiries for NVDA.")
        return {"iv": 0.45, "source": "Yahoo option chain, 2027-01-08 ATM", "of_session": False, "note": "n"}

    monkeypatch.setattr(G, "_yahoo_iv", flaky)
    assert G.chain_iv("NVDA")["iv"] == 0.45 and calls["n"] == 2  # second ask answered, and it was saved

    def down(key):
        raise G.DataError("Yahoo lists no option expiries for NVDA.")

    monkeypatch.setattr(G, "_yahoo_iv", down)
    got = G.chain_iv("NVDA")
    assert got["iv"] == 0.45 and "last good reading" in got["source"]
    with pytest.raises(G.DataError):
        G.chain_iv("TSLA")  # never read: nothing to fall back on, and no IV is invented

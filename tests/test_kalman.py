"""Kalman filter (src/edgewise/quant/kalman.py) and its route. No network: bars come from a stub."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from edgewise.api import lab_kalman
from edgewise.quant import kalman as K

FIXTURE = Path(__file__).resolve().parents[1] / "ui" / "tests" / "fixtures" / "kalman-fixture.json"


def simulate(seed: int, n: int, q: float, r: float) -> np.ndarray:
    """A local linear trend: level and trend drift with noise q * Qs, each tick adds noise of variance r."""
    rng = np.random.default_rng(seed)
    chol = np.linalg.cholesky(q * K.QS)
    x, out = np.zeros(2), []
    for _ in range(n):
        x = K.F @ x + chol @ rng.standard_normal(2)
        out.append(x[0] + math.sqrt(r) * rng.standard_normal())
    return np.array(out)


def test_tune_recovers_q_and_r_long_series():
    # measured 2026-12-05 over 12 seeds at n=2000: q within -13..+11%, r within -4..+7%; the bounds below are looser
    for seed in range(8):
        fit = K.tune(simulate(seed, 2000, 0.05, 4.0))
        assert fit["q"] == pytest.approx(0.05, rel=0.25), seed
        assert fit["r"] == pytest.approx(4.0, rel=0.12), seed
        assert not any(fit["at_bound"].values())


def test_tune_recovers_q_and_r_at_page_size():
    # the page tunes on 300 observations: measured q -34..+27%, r -17..+19% over 12 seeds
    for seed in range(8):
        fit = K.tune(simulate(seed, 300, 0.05, 4.0))
        assert fit["q"] == pytest.approx(0.05, rel=0.45), seed
        assert fit["r"] == pytest.approx(4.0, rel=0.30), seed


def test_tuned_beats_wrong_params_and_loglik_matches_run():
    y = simulate(3, 500, 0.05, 4.0)
    fit = K.tune(y)
    assert K.loglik(y, fit["q"], fit["r"]) >= K.loglik(y, 0.05 * 20, 4.0 * 0.2)
    assert K.loglik(y, 0.05, 4.0) == pytest.approx(K.run(y, 0.05, 4.0)["loglik"], abs=1e-9)


def test_steady_state_gain_matches_riccati():
    for q, r in ((0.05, 4.0), (1e-3, 1.0), (2.0, 0.5)):
        f = K.run(simulate(1, 3000, q, r), q, r)
        ss = K.steady_state(q, r)
        assert f["k0"][-1] == pytest.approx(ss["k0"], abs=1e-9)
        assert f["k1"][-1] == pytest.approx(ss["k1"], abs=1e-9)
        assert f["pred_var"][-1] == pytest.approx(ss["pred_var"], rel=1e-9)
        assert f["s"][-1] == pytest.approx(ss["s"], rel=1e-9)


def test_no_lookahead_rows_do_not_change_when_later_data_arrives():
    y = simulate(5, 200, 0.05, 4.0)
    full, part = K.run(y, 0.05, 4.0), K.run(y[:120], 0.05, 4.0)
    for k in ("level", "trend", "p00", "pred", "s", "v", "k0"):
        np.testing.assert_array_equal(full[k][:120], part[k])


def test_rows_and_innovations():
    y = simulate(2, 50, 0.05, 4.0)
    f = K.run(y, 0.05, 4.0)
    assert np.isnan(f["v"][:2]).all() and not np.isnan(f["v"][2:]).any()
    np.testing.assert_allclose(f["v"][2:], y[2:] - f["pred"][2:])
    np.testing.assert_allclose(f["s"][2:], f["pred_var"][2:] + 4.0)
    assert f["level"][1] == y[1] and f["trend"][1] == y[1] - y[0]
    # the update never raises the variance: P after <= P before
    assert (f["p00"][2:] <= f["pred_var"][2:] + 1e-12).all()
    # innovations of a correctly specified filter are white and have variance s on average
    big = K.run(simulate(9, 4000, 0.05, 4.0), 0.05, 4.0)
    z = big["v"][2:] / np.sqrt(big["s"][2:])
    assert abs(z.mean()) < 0.06 and abs(z.std() - 1) < 0.06


def test_forecast_cone_widens_and_follows_the_trend():
    st = {"x": [10.0, 0.5], "p": [1.0, 0.1, 0.2]}
    fc = K.forecast(st, 0.05, 4.0, 16)
    assert len(fc["mean"]) == 16 and fc["mean"][0] == pytest.approx(10.5) and fc["mean"][15] == pytest.approx(18.0)
    assert all(b > a for a, b in zip(fc["sd"], fc["sd"][1:], strict=False))
    assert fc["sd"][0] == pytest.approx(math.sqrt(1.0 + 0.2 + 0.2 + 0.05 / 3 + 4.0))


def test_tune_refuses_a_flat_or_short_series():
    with pytest.raises(ValueError):
        K.tune(np.full(100, 5.0))
    with pytest.raises(ValueError):
        K.tune(np.arange(10.0))
    with pytest.raises(ValueError):
        K.run(np.array([1.0, 2.0]), 1.0, 1.0)


def _rows(f: dict) -> dict:
    keys = ("level", "trend", "p00", "p01", "p11", "pred", "pred_var", "s", "v", "k0", "k1")
    return {k: [None if (isinstance(x, float) and math.isnan(x)) else x for x in f[k].tolist()] for k in keys}


def test_write_fixture_for_the_typescript_mirror():
    """ui/tests/kalmanmath.test.ts must reproduce these rows to 1e-9. Rewritten each run (deterministic)."""
    cases = []
    for name, seed, n, q, r in (("trend", 11, 120, 0.05, 4.0), ("smooth", 12, 80, 1e-4, 0.25), ("jumpy", 13, 60, 3.0, 9.0)):
        y = simulate(seed, n, q, r)
        f = K.run(y, q, r)
        cases.append({"name": name, "q": q, "r": r, "y": y.tolist(), **_rows(f), "loglik": f["loglik"], "state": f["state"],
                      "forecast": K.forecast(f["state"], q, r, 16), "steady": K.steady_state(q, r)})
    text = json.dumps({"note": "written by tests/test_kalman.py; read by ui/tests/kalmanmath.test.ts", "cases": cases})
    if not FIXTURE.exists() or FIXTURE.read_text() != text:
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(text)
    assert json.loads(FIXTURE.read_text())["cases"][0]["name"] == "trend"


# ── the route, with bars from a stub ───────────────────────────────────────────────────────────────────────────────────

def _bars(n: int, tf_s: int, end_age_s: float, seed: int = 4) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    last = pd.Timestamp.now(tz="UTC").floor("s") - pd.Timedelta(seconds=end_age_s)
    idx = pd.date_range(end=last, periods=n, freq=f"{tf_s}s")
    px = 100 * np.exp(np.cumsum(rng.normal(0, 4e-4, n)) + rng.normal(0, 2e-4, n))
    return pd.DataFrame({"open": px, "high": px, "low": px, "close": px, "volume": 1.0}, index=idx)


@pytest.fixture
def client(monkeypatch):
    lab_kalman._cache.clear()
    lab_kalman._keyed.clear()
    app = FastAPI()
    app.include_router(lab_kalman.router)
    return TestClient(app)


def test_route_live_series(monkeypatch, client):
    monkeypatch.setattr(K, "_bars", lambda s, tf, days: (_bars(900, 1, 3.0), "Binance") if tf == "1s" else pytest.fail(tf))
    r = client.get("/api/lab/kalman/series", params={"symbol": "BINANCE:BTCUSDT"})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["live"] is True and d["tf"] == "1s" and d["step_s"] == 1 and d["source"] == "Binance"
    assert len(d["y"]) == len(d["price"]) == len(d["t"]) == d["hist_n"] == K.HIST
    assert len(d["filtered"]["level"]) == K.HIST and d["filtered"]["v"][0] is None
    assert d["params"]["q"] > 0 and d["params"]["r"] > 0 and len(d["forecast"]["mean"]) == K.HORIZON
    again = client.get("/api/lab/kalman/series", params={"symbol": "BINANCE:BTCUSDT"}).json()
    assert again == d  # served from the cache


def test_route_closed_market_replays_after_the_tune_window(monkeypatch, client):
    df = _bars(1200, 60, 40 * 3600)  # built once: a stub that reads the clock on each call would shift a second between requests
    monkeypatch.setattr(K, "_bars", lambda s, tf, days: (df, "Yahoo Finance"))
    d = client.get("/api/lab/kalman/series", params={"symbol": "NASDAQ:NVDA"}).json()
    assert d["live"] is False and d["tf"] == "1m" and d["step_s"] == 60
    assert len(d["y"]) == K.HIST + K.REPLAY and d["hist_n"] == K.HIST
    assert d["sessions"] == 3 and d["session"] == 0  # 1200 gap-free bars: windows of 420, 420 and 360
    assert d["params"]["to"] == d["t"][K.HIST - 1]  # the tune ends where the replay starts
    older = client.get("/api/lab/kalman/series", params={"symbol": "NASDAQ:NVDA", "session": 1}).json()
    assert older["session"] == 1 and older["t"][-1] == d["t"][0] - 60


def test_windows_break_at_a_gap_and_never_cross_it():
    """A night or weekend between two bars is a price jump the filter must not learn from."""
    a = pd.date_range("2026-12-03 14:30", periods=390, freq="60s", tz="UTC")
    b = pd.date_range("2026-12-04 14:30", periods=390, freq="60s", tz="UTC")
    idx = a.append(b)
    w = K.windows(idx, "1m")
    assert all(hi <= 390 or lo >= 390 for lo, hi in w)  # no window straddles the night
    assert w[0] == (390 + 390 - 390, 780)  # the latest session: all of day 2 (390 < 420)
    assert w[1] == (0, 390)
    assert K.windows(idx[:150], "1m") == []  # under the 200-bar floor
    lunch = pd.date_range("2026-12-04 02:00", periods=180, freq="60s", tz="UTC").append(
        pd.date_range("2026-12-04 06:30", periods=140, freq="60s", tz="UTC"))
    assert K.windows(lunch, "1m") == [(0, 320)]  # a 2.5 h lunch break does not split the day
    daily = pd.date_range("2024-01-01", periods=900, freq="D", tz="UTC")
    assert K.windows(daily, "1d")[0] == (480, 900)


def test_route_unknown_symbol_and_source_failure(monkeypatch, client):
    assert client.get("/api/lab/kalman/series", params={"symbol": "NASDAQ:ZZZZ"}).status_code == 404
    monkeypatch.setattr(K, "_bars", lambda *a: (_ for _ in ()).throw(K.DataError("no data from yfinance")))
    r = client.get("/api/lab/kalman/series", params={"symbol": "IDX:BBCA"})
    assert r.status_code == 502 and "no data" in r.json()["detail"]
    assert any(s["symbol"] == "IDX:BBCA" for s in client.get("/api/lab/kalman/symbols").json())

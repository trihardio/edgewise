"""Range forecast (src/edgewise/quant/range.py): HAR beats the naive range out of sample, with no lookahead."""

import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import DataError
from edgewise.quant import range as rg


def _bars(n: int = 3500, seed: int = 4) -> pd.DataFrame:
    """Prices with clustered volatility: ln(vol) is an AR(1) (phi 0.97), range = vol x noise."""
    rng = np.random.default_rng(seed)
    h = np.zeros(n)
    for t in range(1, n):
        h[t] = 0.97 * h[t - 1] + 0.15 * rng.standard_normal()
    vol = 0.01 * np.exp(h)
    close = 100 * np.exp(np.cumsum(vol * rng.standard_normal(n) * 0.5))
    span = vol * np.exp(0.3 * rng.standard_normal(n))  # ln(High/Low)
    idx = pd.bdate_range("2005-01-03", periods=n)
    return pd.DataFrame({"Open": close, "High": close * np.exp(span / 2), "Low": close * np.exp(-span / 2), "Close": close}, index=idx)


def test_har_beats_naive_and_band_covers_about_80_percent():
    f = rg.features(_bars(), None)
    ev = rg.evaluate(f, ("naive", "mean5", "mean22", "har"))
    har = ev["models"]["har"]
    assert har["gain"] > 0.15 and har["t"] > 5  # clustering makes yesterday's range a noisy signal; HAR averages it
    assert 0.74 < har["coverage"] < 0.86
    assert ev["models"]["naive"]["gain"] == 0.0


def test_fit_uses_only_rows_up_to_the_origin():
    f = rg.features(_bars(1500), None)
    b1, _ = rg._fit(f, ["d", "w", "m"], 1200)
    g = f.copy()
    g.iloc[1201:] = 99.0  # corrupt every row after the origin; row 1200 (the last target the fit may see) stays
    b2, _ = rg._fit(g, ["d", "w", "m"], 1200)
    assert np.allclose(b1, b2)
    g.iloc[1200, g.columns.get_loc("d")] = 99.0  # the target at the origin IS used, so this must change the fit
    assert not np.allclose(b1, rg._fit(g, ["d", "w", "m"], 1200)[0])


def test_too_little_history_is_refused():
    f = rg.features(_bars(1200), None)
    with pytest.raises(DataError, match="out-of-sample"):
        rg.evaluate(f, ("naive", "har"))


def test_flat_bar_is_dropped_not_zero_range():
    d = _bars(60)
    d.iloc[30, d.columns.get_loc("High")] = d["Low"].iloc[30]
    f = rg.features(d, None)
    assert d.index[30] not in f.index and np.isfinite(f.to_numpy()).all()


def _fc(close: float = 20000.0) -> dict:
    """A hand-made forecast: median range 2% of price (400 pts), 80% band 1.2%-3.5%."""
    mu = float(np.log(np.log(1.02)))
    q = [float(np.log(np.log(1 + p)) - mu) for p in (0.010, 0.012, 0.015, 0.017, 0.019, 0.020, 0.022, 0.025, 0.029, 0.035, 0.042)]
    pts = lambda p: close * p
    return {"key": "NQ", "for_date": "2026-01-02", "close": close, "mu": mu, "levels": rg.LEVELS, "resid_q": q,
            "median": {"pct": 2.0, "points": pts(0.02)},
            "band80": {"low_pct": 1.2, "high_pct": 3.5, "low_points": pts(0.012), "high_points": pts(0.035)},
            "contracts": [{"symbol": "NQ", "name": "", "per_point": 20.0, "step": 1},
                          {"symbol": "MNQ", "name": "", "per_point": 2.0, "step": 1}]}


def test_frac_undoes_both_logs_and_exceed_reads_the_quantiles():
    assert rg.frac(float(np.log(np.log(1.02)))) == pytest.approx(0.02)
    fc = _fc()
    assert rg.exceed(fc, 400.0) == pytest.approx(0.5)        # the median range is topped half the time
    assert rg.exceed(fc, 700.0) == pytest.approx(0.10)       # the 80% band's high: 10% of days
    assert rg.exceed(fc, 10.0) == 0.95 and rg.exceed(fc, 5000.0) == pytest.approx(0.05)  # beyond the known quantiles


def test_unfinished_last_bar_is_dropped():
    d = _bars(30)
    d.index = pd.bdate_range(end="2026-11-25", periods=30)
    ny = lambda s: pd.Timestamp(s, tz="America/New_York")
    assert len(rg._finished(d, "America/New_York", (17, 0), ny("2026-11-25 12:00"))) == 29  # still trading
    assert len(rg._finished(d, "America/New_York", (17, 0), ny("2026-11-25 17:30"))) == 30  # closed
    assert len(rg._finished(d, "America/New_York", (17, 0), ny("2026-11-24 20:00"))) == 29  # a bar dated tomorrow


def test_models_without_a_vol_index_keep_the_naive_benchmark():
    ev = rg.evaluate(rg.features(_bars(), None), tuple(m for m in rg.MODELS if "iv" not in rg.COLS.get(m, [])))
    assert set(ev["models"]) == {"naive", "mean5", "mean22", "har"}


def test_range_size_follows_risk_yaml(monkeypatch):
    from edgewise.portfolio import risk

    limits = {"account": {"risk_per_trade_pct": 1.0}, "position": {"max_position_pct": 20.0}}
    monkeypatch.setattr(risk, "_config", lambda: ({}, limits))
    out = risk.range_size(_fc(), equity=1_000_000, stop_pct=50, contract="MNQ")
    low, mid, high = out["rows"]
    # median range 400 pts, stop 200 pts, MNQ $2/pt: $400 a contract; $10,000 risk allows 25
    assert (mid["stop_points"], mid["qty_by_risk"]) == (200.0, 25.0)
    # MNQ notional 20,000 x 2 = $40,000; the 20% cap is $200,000: 5 contracts, and the cap binds
    assert (mid["qty_by_cap"], mid["qty"], mid["binding"]) == (5.0, 5.0, "max_position_pct")
    assert mid["risk_amount"] == 2000.0 and mid["position_pct"] == 20.0
    assert low["stop_points"] < mid["stop_points"] < high["stop_points"]  # a wider day, a wider stop, a smaller size
    assert low["qty_by_risk"] > mid["qty_by_risk"] > high["qty_by_risk"]
    assert mid["range_exceeds_stop"] > 0.9 and out["ok"]
    # asking for more risk than the limit is cut to the limit and fails its check
    over = risk.range_size(_fc(), equity=1_000_000, stop_pct=50, contract="MNQ", risk_pct=3)
    assert over["risk_pct_used"] == 1.0 and not over["ok"] and over["rows"][1]["qty_by_risk"] == 25.0
    # less risk than the limit is allowed
    assert risk.range_size(_fc(), 1_000_000, 50, "MNQ", 0.5)["rows"][1]["qty_by_risk"] == 12.0
    # a small account: the cap allows no contract, and the size check says so
    small = risk.range_size(_fc(), equity=50_000, stop_pct=50, contract="NQ")
    assert small["rows"][1]["qty"] == 0 and not small["ok"]
    with pytest.raises(ValueError, match="Unknown contract"):
        risk.range_size(_fc(), 50_000, 50, "ZZ")
    with pytest.raises(ValueError, match="Equity"):
        risk.range_size(_fc(), 0)


def test_size_route_sizes_from_the_forecast_and_rejects_bad_input(monkeypatch):
    from fastapi.testclient import TestClient

    from edgewise.api import app as api

    monkeypatch.setattr(api.q_range, "forecast", lambda key="NQ": {**_fc(), "key": str(key).upper()})
    api._cache.pop(("quant", "range", "RTY"), None)
    try:
        c = TestClient(api.app)
        ok = c.get("/api/quant/range/size", params={"asset": "rty", "equity": 1_000_000, "stop_pct": 50, "contract": "MNQ"})
        assert ok.status_code == 200 and ok.json()["rows"][1]["qty_by_risk"] == 25.0
        assert c.get("/api/quant/range/size", params={"asset": "ZZ", "equity": 1000}).status_code == 404
        assert c.get("/api/quant/range/size", params={"asset": "RTY"}).status_code == 422                    # no equity
        assert c.get("/api/quant/range/size", params={"asset": "RTY", "equity": 1000, "contract": "ZZ"}).status_code == 422
    finally:
        api._cache.pop(("quant", "range", "RTY"), None)  # the hand-made forecast must not outlive the test

"""CAPM maths on synthetic closes: no network."""

import numpy as np
import pandas as pd
import pytest

from edgewise.quant import capm


def closes(rets, start="2020-01-01"):
    idx = pd.date_range(start, periods=len(rets) + 1, freq="B")
    return pd.Series(100 * np.cumprod(np.r_[1.0, 1 + np.asarray(rets)]), index=idx)


@pytest.fixture
def market():
    rng = np.random.default_rng(3)
    return rng.normal(0.0004, 0.01, 600)


def test_beta_against_itself_is_one(market):
    m = closes(market)
    r = capm.rolling_capm(m, m, window=100).dropna()
    assert np.allclose(r["beta"], 1)
    assert np.allclose(r["alpha"], 0, atol=1e-9) and np.allclose(r["r2"], 1) and np.allclose(r["resid_vol"], 0, atol=1e-6)


def test_double_the_benchmark_has_beta_two(market):
    r = capm.rolling_capm(closes(2 * market), closes(market), window=100).dropna()
    assert np.allclose(r["beta"], 2) and np.allclose(r["r2"], 1)


def test_alpha_and_residual_vol_are_recovered(market):
    rng = np.random.default_rng(4)
    daily_alpha, noise = 0.0005, 0.004
    asset = daily_alpha + 1.3 * market + rng.normal(0, noise, len(market))
    r = capm.rolling_capm(closes(asset), closes(market), window=600).dropna()
    assert len(r) == 1
    assert r["beta"].iloc[0] == pytest.approx(1.3, abs=0.05)
    assert r["alpha"].iloc[0] == pytest.approx(daily_alpha * 252, abs=0.06)  # alpha is noisy on 600 days
    assert r["resid_vol"].iloc[0] == pytest.approx(noise * np.sqrt(252), rel=0.08)
    assert 0 < r["r2"].iloc[0] < 1


def test_risk_free_rate_moves_alpha_by_minus_one_minus_beta_times_rf(market):
    a, m = closes(1.5 * market), closes(market)
    a0 = capm.rolling_capm(a, m, window=100)["alpha"].iloc[-1]
    a4 = capm.rolling_capm(a, m, window=100, rf=0.04)["alpha"].iloc[-1]
    assert a4 - a0 == pytest.approx(-(1 - 1.5) * 0.04, abs=1e-9)  # alpha moves by -(1 - beta) x rf


def test_missing_dates_become_longer_returns_not_zeros(market):
    m, a = closes(market), closes(market)
    gap = a.drop(a.index[250:253])  # the asset did not trade for three days
    r = capm.align_returns(gap, m)
    assert len(r) == len(m) - 3 - 1 and not r.isna().any().any()
    assert np.allclose(r["asset"], r["bench"])  # same prices on common dates: identical returns, no fake zeros
    assert np.allclose(capm.rolling_capm(gap, m, window=100)["beta"].dropna(), 1)


def test_causal_later_bars_do_not_change_earlier_values(market):
    rng = np.random.default_rng(5)
    asset = 1.2 * market + rng.normal(0, 0.005, len(market))
    full = capm.rolling_capm(closes(asset), closes(market), window=120)
    cut = 400
    part = capm.rolling_capm(closes(asset[:cut]), closes(market[:cut]), window=120)
    shared = part.index
    pd.testing.assert_frame_equal(full.loc[shared], part, check_exact=False, atol=1e-10)
    # and altering the future leaves the past untouched
    asset2, market2 = asset.copy(), market.copy()
    asset2[cut:], market2[cut:] = rng.normal(0, 0.05, len(asset) - cut), rng.normal(0, 0.05, len(asset) - cut)
    alt = capm.rolling_capm(closes(asset2), closes(market2), window=120)
    pd.testing.assert_frame_equal(full.loc[shared], alt.loc[shared], check_exact=False, atol=1e-10)


def test_short_history_gives_nan_not_a_number(market):
    r = capm.rolling_capm(closes(market[:50]), closes(market[:50]), window=100)
    assert r.isna().all().all()


def test_expected_return_is_a_point_on_the_security_market_line():
    assert capm.expected_return(1.0, 0.04, 0.06) == pytest.approx(0.10)
    assert capm.expected_return(0.0, 0.04, 0.06) == pytest.approx(0.04)
    assert capm.expected_return(1.5, 0.04, 0.06) == pytest.approx(0.13)


def test_profile_reads_two_frames(monkeypatch, market):
    import edgewise.data.market as mk

    def fake(sym, tf, start=None, end=None, use_cache=True):
        c = closes(2 * market if sym == "A" else market)
        c.index = c.index.tz_localize("Asia/Jakarta").tz_convert("UTC")  # Jakarta midnight stamped in UTC
        return pd.DataFrame({"close": c})

    monkeypatch.setattr(mk, "load_ohlcv", fake)
    p = capm.profile("A", "B", window=200, rf=0.03, premium=0.05)
    assert p["beta"] == pytest.approx(2) and p["expected_return"] == pytest.approx(0.03 + 2 * 0.05)
    assert p["asof"] == closes(market).index[-1].date().isoformat()  # the UTC shift did not move the date

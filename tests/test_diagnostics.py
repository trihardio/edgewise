"""Time-series tests (src/edgewise/quant/diagnostics.py) on simulated series whose answer is known."""

import numpy as np
import pandas as pd

from edgewise.quant import diagnostics as dg

RNG = np.random.default_rng(7)


def ar1(phi: float, n: int, rng=RNG) -> np.ndarray:
    e, x = rng.standard_normal(n), np.zeros(n)
    for t in range(1, n):
        x[t] = phi * x[t - 1] + e[t]
    return x


def test_adf_tells_a_random_walk_from_a_reverting_series():
    assert dg.adf(np.cumsum(RNG.standard_normal(1500)))["unit_root"]
    assert not dg.adf(ar1(0.9, 1500))["unit_root"]


def test_ljung_box_finds_autocorrelation_and_volatility_clustering():
    assert not dg.ljung_box(RNG.standard_normal(1500))["structure"]
    assert dg.ljung_box(ar1(0.3, 1500))["structure"]
    # GARCH(1,1): returns uncorrelated, squared returns clustered
    n, h, r = 3000, np.empty(3000), np.empty(3000)
    h[0] = 1.0
    z = RNG.standard_normal(n)
    for t in range(n):
        if t:
            h[t] = 0.05 + 0.1 * r[t - 1] ** 2 + 0.85 * h[t - 1]
        r[t] = np.sqrt(h[t]) * z[t]
    assert dg.ljung_box(r * r)["structure"]
    assert dg.ljung_box(r, 10, fitted=2)["df"] == 8


def test_volatility_clustering_does_not_pass_for_predictable_returns():
    rng = np.random.default_rng(21)
    raw = scaled = 0
    for _ in range(60):
        n, h, r = 1500, np.empty(1500), np.empty(1500)
        h[0] = 1.0
        z = rng.standard_t(4, n) / np.sqrt(2)
        for t in range(n):
            if t:
                h[t] = 0.02 + 0.15 * r[t - 1] ** 2 + 0.83 * h[t - 1]
            r[t] = np.sqrt(h[t]) * z[t]
        raw += dg.ljung_box(r)["structure"]
        scaled += dg.ljung_box(dg.vol_scaled(r))["structure"]
    assert raw > 20 and scaled <= 8  # scaled near the 5% false-alarm rate (3 of 60)


def test_jarque_bera_sizes_the_tails():
    assert dg.jarque_bera(RNG.standard_normal(2000))["normal"]
    t3 = dg.jarque_bera(RNG.standard_t(3, 2000))
    assert not t3["normal"] and t3["excess_kurtosis"] > 2


def test_variance_ratio_rejects_about_5_percent_of_random_walks():
    rng = np.random.default_rng(11)
    rej = sum(dg.variance_ratio(np.cumsum(rng.standard_normal(1000)), 5)["p"] < 0.05 for _ in range(300))
    assert 3 <= rej <= 30  # about 15 expected
    trend = dg.variance_ratio(np.cumsum(ar1(0.3, 1500)), 5)
    assert trend["vr"] > 1.2 and trend["p"] < 0.01
    rev = dg.variance_ratio(np.cumsum(ar1(-0.3, 1500)), 5)
    assert rev["vr"] < 0.8 and rev["p"] < 0.01


def test_hurst_and_half_life():
    assert abs(dg.hurst(np.cumsum(RNG.standard_normal(3000))) - 0.5) < 0.1
    assert abs(dg.half_life(ar1(0.9, 3000)) - np.log(0.5) / np.log(0.9)) < 2.5
    assert dg.half_life(np.cumsum(RNG.standard_normal(500)) + np.arange(500)) is None


def test_cointegration_pair_and_basket():
    x = np.cumsum(RNG.standard_normal(1500)) + 100
    y = 2 * x + ar1(0.5, 1500)
    eg = dg.engle_granger(y, x)
    assert eg["cointegrated"] and abs(eg["y_on_x"]["beta"] - 2) < 0.05
    other = np.cumsum(np.random.default_rng(3).standard_normal(1500)) + 100
    assert not dg.engle_granger(other, x)["cointegrated"]
    df = pd.DataFrame({"x": np.exp(x / 100), "y": np.exp(y / 100), "z": np.exp(other / 100)})
    j = dg.johansen(df)
    assert j["rank"] == 1 and j["half_life"] is not None
    assert dg.johansen(df[["x", "z"]])["rank"] == 0


def test_profile_reads_every_test():
    idx = pd.bdate_range("2020-01-01", periods=1500)
    close = pd.Series(np.exp(np.cumsum(RNG.standard_t(4, 1500) * 0.01)) * 1000, idx)
    p = dg.profile(close)
    assert {r["test"] for r in p["readings"]} == {"ADF on price", "Ljung-Box on returns",
                                                    "Ljung-Box on squared returns", "Jarque-Bera", "Variance ratio"}
    assert p["adf_price"]["unit_root"] and p["regime"] in ("random walk", "trending", "mean-reverting")
    assert p["jb"]["excess_kurtosis"] > 1


def test_trade_series_flags_streaks():
    assert dg.trade_series([1.0] * 10) is None
    assert dg.trade_series(RNG.standard_normal(400))["independent"]
    streaky = np.repeat(RNG.choice([-1.0, 2.0], 80), 5) + RNG.standard_normal(400) * 0.1
    assert not dg.trade_series(streaky)["independent"]

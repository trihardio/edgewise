"""Range-based volatility estimators checked against simulated prices whose true volatility is known.

Each bar is a 400-step random walk in log price, so high and low are real path extremes. Three worlds:
no drift and no gaps (every estimator should find σ), strong drift (Parkinson and Garman-Klass overstate it,
Rogers-Satchell and Yang-Zhang do not), and opening gaps (the pure range estimators miss the gap, Yang-Zhang, GKYZ and
close-to-close include it). Plus Yang-Zhang's weight k and the efficiency ordering versus close-to-close.
"""
import numpy as np
import pandas as pd
import pytest

from edgewise.ta import volatility as vol

SIGMA = 0.01  # per-bar volatility of the continuous path


def simulate(n_bars: int, drift: float = 0.0, jump_sd: float = 0.0, steps: int = 400, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    jumps = rng.normal(0, jump_sd, n_bars) if jump_sd else np.zeros(n_bars)
    inc = rng.normal(drift / steps, SIGMA / np.sqrt(steps), (n_bars, steps))
    path = np.cumsum(inc, axis=1)
    o = np.empty(n_bars)
    c = np.empty(n_bars)
    hi, lo = np.empty(n_bars), np.empty(n_bars)
    prev = np.log(100.0)
    for i in range(n_bars):
        o[i] = prev + jumps[i]
        p = o[i] + path[i]
        hi[i], lo[i], c[i] = max(o[i], p.max()), min(o[i], p.min()), p[-1]
        prev = c[i]
    idx = pd.date_range("2020-01-01", periods=n_bars, freq="D")
    return pd.DataFrame(np.exp(np.c_[o, hi, lo, c]), index=idx, columns=["open", "high", "low", "close"])


def per_bar(series: pd.Series) -> float:
    """Annualised % with periods_per_year = 1 → per-bar volatility as a fraction."""
    return float(series.iloc[-1]) / 100


def full(est, df: pd.DataFrame) -> float:
    return per_bar(est(df, len(df) - 1, periods_per_year=1))


@pytest.fixture(scope="module")
def plain():
    return simulate(3000)


def test_every_estimator_finds_sigma_without_drift_or_gaps(plain):
    for name, est in vol.ESTIMATORS.items():
        assert full(est, plain) == pytest.approx(SIGMA, rel=0.06), name


def test_drift_inflates_parkinson_not_rogers_satchell_or_yang_zhang():
    # 4000 steps a bar: sampled highs/lows understate the true extremes, which biases Rogers-Satchell low under drift
    # (measured 0.86σ at 100 steps, 0.92σ at 400, 0.98σ at 6400); the estimator itself is drift-free in the limit
    df = simulate(1500, drift=2 * SIGMA, steps=4000)
    assert full(vol.parkinson, df) > 1.15 * SIGMA
    assert full(vol.garman_klass, df) > 1.05 * SIGMA
    assert full(vol.rogers_satchell, df) == pytest.approx(SIGMA, rel=0.06)
    assert full(vol.yang_zhang, df) == pytest.approx(SIGMA, rel=0.06)


def test_opening_gaps_are_seen_only_by_estimators_that_read_the_open():
    df = simulate(3000, jump_sd=SIGMA)  # gap variance = path variance: total = 2σ²
    total = np.sqrt(2) * SIGMA
    for est in (vol.yang_zhang, vol.gkyz, vol.close_to_close):
        assert full(est, df) == pytest.approx(total, rel=0.08), est.__name__
    for est in (vol.parkinson, vol.garman_klass, vol.rogers_satchell):
        assert full(est, df) < 1.15 * SIGMA, est.__name__  # the gap is invisible inside the bar


def test_yang_zhang_weight():
    assert vol.yz_k(20) == pytest.approx(0.34 / (1.34 + 21 / 19))
    assert 0 < vol.yz_k(2) < vol.yz_k(500) < 0.34 / 2.34 + 1e-9
    with pytest.raises(ValueError):
        vol.yang_zhang(simulate(30), n=1)


def test_range_estimators_are_more_efficient_than_close_to_close(plain):
    """Spread of 20-bar estimates around σ: the range estimators are several times tighter."""
    spread = {name: float(np.var(est(plain, 20, periods_per_year=1).dropna() / 100)) for name, est in vol.ESTIMATORS.items()}
    for name in ("parkinson", "garman_klass", "rogers_satchell", "yang_zhang"):
        assert spread["close_to_close"] / spread[name] > 2.5, (name, spread)


def test_windows_and_units(plain):
    yz = vol.yang_zhang(plain, 20, periods_per_year=365)
    assert yz.iloc[:20].isna().all() and yz.iloc[20:].notna().all()  # needs n bars plus the previous close
    assert float(yz.iloc[-1]) == pytest.approx(100 * SIGMA * np.sqrt(365), rel=0.35)  # annualised %
    flat = plain.copy()
    flat[["open", "high", "low", "close"]] = 50.0
    assert (vol.garman_klass(flat, 5).dropna() == 0).all()  # zero range, zero volatility, never negative

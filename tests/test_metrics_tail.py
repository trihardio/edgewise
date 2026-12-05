"""Tail-risk metrics added 2026-12-05 (round 9): VaR, expected shortfall, time under water, worst 5% of trades."""

import numpy as np
import pandas as pd

from edgewise.backtest.metrics import stats, underwater_days


def test_underwater_days_peak_to_recovery_in_days():
    idx = pd.date_range("2024-01-01", periods=8, freq="D")
    eq = pd.Series([100, 110, 105, 100, 111, 111, 109, 112], index=idx, dtype=float)
    # spells: 110 on day 1 → recovered day 4 (3 days); 111 on day 5 → recovered day 7 (2 days)
    assert underwater_days(eq) == 3.0


def test_underwater_days_open_spell_counts_to_last_bar():
    idx = pd.date_range("2024-01-01", periods=5, freq="D")
    eq = pd.Series([100, 120, 90, 95, 99], index=idx, dtype=float)
    assert underwater_days(eq) == 3.0
    assert underwater_days(pd.Series([1.0, 2.0, 3.0])) == 0.0  # never below a peak
    assert underwater_days(pd.Series([3.0, 2.0, 1.0])) == 2.0  # no dates: bars


def test_var_es_and_trade_tail():
    rng = np.random.default_rng(1)
    idx = pd.date_range("2020-01-01", periods=2001, freq="D")
    eq = pd.Series(100 * np.cumprod(np.r_[1.0, 1 + rng.normal(0, 0.01, 2000)]), index=idx)
    trades = pd.DataFrame({"pnl": [10.0] * 18 + [-10.0, -30.0], "r": [1.0] * 18 + [-1.0, -3.0],
                           "bars": [1] * 20, "reason": ["target"] * 18 + ["stop"] * 2})
    s = stats(trades, eq, "1d", 100.0)
    r = eq.pct_change().dropna()
    assert abs(s["var95_pct"] - (-100 * r.quantile(0.05))) < 1e-12
    assert s["es975_pct"] > s["var95_pct"] > 0  # the tail average lies beyond the 95% line
    assert 1.5 < s["var95_pct"] < 1.8  # normal 1% daily: 1.645%
    assert s["tail5_r"] == -3.0  # worst 5% of 20 trades = the single worst trade
    trades40 = pd.concat([trades, trades], ignore_index=True)
    assert stats(trades40, eq, "1d", 100.0)["tail5_r"] == -3.0  # 2 worst of 40: both -3R

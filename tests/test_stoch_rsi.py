"""Stochastic RSI: hand-computed values, range, warm-up, causality and DSL wiring. Run: make test"""

import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import synthetic
from edgewise.strategies.expr import Evaluator
from edgewise.ta.library import stoch_rsi


def _close(vals):
    return pd.Series(vals, index=pd.date_range("2024-01-01", periods=len(vals), freq="D", tz="UTC"), dtype=float)


def test_hand_computed_values():
    # rsi_n=2 (Wilder alpha 0.5): RSI = nan, nan, 100, 50, 83.33, 50, 50 for closes 10,11,12,11,13,12,12
    k, d = stoch_rsi(_close([10, 11, 12, 11, 13, 12, 12]), rsi_n=2, stoch_n=2, k=1, d=1)
    assert k.iloc[:3].isna().all()
    assert k.iloc[3] == pytest.approx(0.0)      # RSI 50 is the low of [100, 50]
    assert k.iloc[4] == pytest.approx(100.0)    # RSI 83.33 is the high of [50, 83.33]
    assert k.iloc[5] == pytest.approx(0.0)      # RSI 50 is the low of [83.33, 50]
    assert np.isnan(k.iloc[6])                  # RSI flat at 50: range 0, no value
    assert d.equals(k)                          # d=1 leaves K as it is
    k2, d2 = stoch_rsi(_close([10, 11, 12, 11, 13, 12, 12]), rsi_n=2, stoch_n=2, k=2, d=2)
    assert k2.iloc[4] == pytest.approx(50.0) and k2.iloc[5] == pytest.approx(50.0)
    assert d2.iloc[5] == pytest.approx(50.0)


def test_range_and_warmup():
    x = synthetic("stoch", "1h", n=600)["close"]
    k, d = stoch_rsi(x)
    # first RSI at bar 14, first stoch at 14+14-1 = 27, K needs 3 more bars (index 29), D needs 3 more of K (index 31)
    assert k.iloc[:29].isna().all() and k.iloc[29:].notna().all()
    assert d.iloc[:31].isna().all() and d.iloc[31:].notna().all()
    for s in (k, d):
        assert s.dropna().between(-1e-9, 100 + 1e-9).all()  # Linux gives 100.00000000000001


def test_causal():
    x = synthetic("stoch", "1h", n=600)["close"]
    k, d = stoch_rsi(x)
    for t in (100, 300, 599):
        k2, d2 = stoch_rsi(x.iloc[: t + 1])
        assert np.isclose(k.iloc[t], k2.iloc[t]) and np.isclose(d.iloc[t], d2.iloc[t])
    y = x.copy()
    y.iloc[400:] *= 1.5                          # alter later bars: earlier values must not move
    k3, _ = stoch_rsi(y)
    assert np.allclose(k.iloc[:400], k3.iloc[:400], equal_nan=True)


def test_dsl_matches_function():
    df = synthetic("stoch", "1h", n=600)
    ev = Evaluator(df)
    k, d = stoch_rsi(df["close"], 10, 8, 2, 4)
    assert np.allclose(ev.eval("stoch_rsi_k(close,10,8,2,4)"), k, equal_nan=True)
    assert np.allclose(ev.eval("stoch_rsi_d(close,10,8,2,4)"), d, equal_nan=True)
    k0, _ = stoch_rsi(df["close"])
    assert np.allclose(ev.eval("stoch_rsi_k(close)"), k0, equal_nan=True)
    sig = ev.eval_bool("crosses_above(stoch_rsi_k(close), 20) and close > sma(close,50)")
    assert sig.dtype == bool and sig.any()

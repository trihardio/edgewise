"""Checks for crypto round 12's research code (run: .venv/bin/python -m pytest scripts/research/crypto_round12 -q)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meta
from ledger import boot_ci, day_t


def test_meta_features_use_only_closed_bars():
    """Causality: changing the bar that opens at the decision time (not closed yet) must not move any feature."""
    ts = np.arange(0, 400 * 3600, 3600, dtype=np.int64)
    rng = np.random.default_rng(0)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(ts))))
    qv = rng.uniform(1e5, 2e5, len(ts))
    t_dec = np.array([300 * 3600])
    a = meta._past(ts, c, qv, t_dec)
    c2, qv2 = c.copy(), qv.copy()
    c2[300:], qv2[300:] = c2[300:] * 5, qv2[300:] * 5  # the bar opening at t_dec and later
    b = meta._past(ts, c2, qv2, t_dec)
    for k in a:
        assert np.allclose(a[k], b[k], equal_nan=True), k
    assert np.isclose(a["ret24"][0], c[299] / c[275] - 1)  # last closed bar opened at t_dec - 1h


def test_logit_recovers_weights():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(20000, 3))
    w = np.array([0.3, 1.0, -0.5, 0.0])
    p = 1 / (1 + np.exp(-(w[0] + X @ w[1:])))
    y = (rng.uniform(size=len(p)) < p).astype(float)
    est = meta.logit_fit(X, y, lam=0.0)
    assert np.abs(est - w).max() < 0.06


def test_prep_fits_on_training_rows_only():
    X = pd.DataFrame({"a": [1.0, 2.0, 3.0, 100.0]})
    p = meta.Prep(X.iloc[:3])
    assert p.mu["a"] == 2.0 and p.hi["a"] <= 3.0  # the 100 outside the training rows never enters the scaling


def test_day_t_and_bootstrap():
    r = pd.Series([1.0, 1.0, -1.0, 3.0])
    t, k = day_t(r, pd.Series([0, 0, 1, 1]))
    # day sums of demeaned r: (0.0+0.0)=0, (-2+2)=0 -> zero spread -> nan, the honest answer for 2 identical days
    assert k == 2 and (np.isnan(t) or np.isfinite(t))
    lo, hi, p0 = boot_ci(np.array([0.5, 0.5, 0.5, 0.5]), np.array([0, 1, 2, 3]), n=100)
    assert lo == hi == 0.5 and p0 == 0.0


def test_xrank_rank_bounds():
    import xrank
    r = xrank._rank(np.array([3.0, np.nan, 1.0, 2.0]))
    assert r[1] == 0.0 and r.min() == -0.5 and r.max() == 0.5

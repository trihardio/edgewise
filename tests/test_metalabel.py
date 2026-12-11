"""edgewise.quant.metalabel: labels, leakage-free splits, the L2 logistic fit, features without lookahead, the file."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgewise.quant import metalabel as ml


def _bars(n: int = 400, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    c = 1000 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, n)))
    idx = pd.date_range("2020-01-01", periods=n, freq="B", tz="Asia/Jakarta")
    return pd.DataFrame({"open": c * (1 + rng.normal(0, 0.003, n)), "high": c * 1.01, "low": c * 0.99, "close": c,
                         "volume": rng.integers(1_000_000, 5_000_000, n).astype(float)}, index=idx)


def test_triple_barrier_first_touch_and_worst_case():
    hi = np.array([10.0, 10.5, 12.5, 11.0])
    lo = np.array([9.5, 9.8, 10.0, 8.0])
    assert ml.triple_barrier(hi, lo, 0, take=12.0, stop=9.0, horizon=10) == (1, 2)
    assert ml.triple_barrier(hi, lo, 0, take=13.0, stop=9.0, horizon=10) == (-1, 3)
    assert ml.triple_barrier(hi, lo, 0, take=13.0, stop=7.0, horizon=3) == (0, 2)
    both = (np.array([12.5]), np.array([8.5]))  # one bar touches the take and the stop: the stop (worst case)
    assert ml.triple_barrier(*both, 0, take=12.0, stop=9.0, horizon=5)[0] == -1
    assert ml.triple_barrier(np.array([10.0]), np.array([7.5]), 0, take=8.0, stop=11.0, horizon=5, side=-1) == (1, 0)


def test_purged_kfold_never_trains_on_an_overlapping_or_embargoed_trade():
    rng = np.random.default_rng(0)
    t0 = np.sort(rng.uniform(0, 1000, 300))
    t1 = t0 + rng.uniform(1, 40, 300)
    for train, test in ml.purged_kfold(t0, t1, k=5, embargo=10):
        lo, hi = t0[test].min(), t1[test].max()
        assert not set(train) & set(test)
        assert not np.any((t1[train] >= lo) & (t0[train] <= hi + 10))
        assert len(train) > 0


def test_walk_forward_trains_only_on_outcomes_known_before_the_window():
    t0 = np.arange(0, 100, 1.0)
    t1 = t0 + 7
    for start, train, test in ml.walk_forward(t0, t1, [30, 60, 90], embargo=3):
        assert np.all(t1[train] < start - 3)
        assert np.all((t0[test] >= start) & (t0[test] < start + 30))


def test_logistic_recovers_the_signal_and_the_penalty_shrinks_it():
    rng = np.random.default_rng(3)
    X = rng.normal(size=(4000, 3))
    y = (rng.uniform(size=4000) < 1 / (1 + np.exp(-(0.3 + 1.5 * X[:, 0] - 1.0 * X[:, 1])))).astype(int)
    coef, b = ml.fit_logistic(X, y, lam=0.1)
    assert abs(coef[0] - 1.5) < 0.15 and abs(coef[1] + 1.0) < 0.15 and abs(coef[2]) < 0.1 and abs(b - 0.3) < 0.1
    strong, _ = ml.fit_logistic(X, y, lam=5000)
    assert abs(strong[0]) < abs(coef[0]) / 2


def test_bar_features_use_no_future_bar():
    df = _bars()
    bench = df["close"].rename("b") * 0.5
    full = ml.bar_features(df, bench)
    for i in (260, 330, 399):
        cut = ml.bar_features(df.iloc[: i + 1], bench.iloc[: i + 1])
        a, b = full.iloc[i], cut.iloc[-1]
        assert np.allclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True), (i, (a - b).abs().max())
    leaky = df.copy()
    leaky.iloc[300:, leaky.columns.get_loc("close")] *= 3  # change the future only: bar 299 must not move
    assert np.allclose(ml.bar_features(leaky).iloc[299].to_numpy(float), ml.bar_features(df).iloc[299].to_numpy(float),
                       equal_nan=True)
    assert not np.allclose(ml.bar_features(leaky).iloc[320].to_numpy(float),
                           ml.bar_features(df).iloc[320].to_numpy(float), equal_nan=True)  # the check can fail


def test_sector_ranks_strongest_is_zero_and_thin_sectors_are_unranked():
    days = pd.date_range("2024-01-01", periods=2)
    ret = pd.DataFrame({"A": [0.30, 0.1], "B": [0.20, 0.1], "C": [0.25, 0.1], "D": [-0.1, 0.5], "E": [-0.2, 0.5],
                        "F": [0.0, 0.5], "G": [0.9, 0.9]}, index=days)
    liquid = pd.DataFrame(True, index=days, columns=ret.columns)
    sec = {"A": "x", "B": "x", "C": "x", "D": "y", "E": "y", "F": "y", "G": "z"}
    r = ml.sector_ranks(ret, liquid, sec, min_members=3)
    assert r.loc[days[0], "A"] == 0.0 and r.loc[days[0], "D"] == 1.0
    assert r.loc[days[1], "D"] == 0.0 and r.loc[days[1], "A"] == 1.0
    assert r["G"].isna().all()  # one member: no rank


def test_train_save_load_and_apply_at_entry(tmp_path):
    rng = np.random.default_rng(5)
    n = 1200
    X = rng.normal(size=(n, 2))
    S = np.where(rng.uniform(size=n) < 0.5, "s1", "s2")
    y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(X[:, 0] + (S == "s1") * 0.5)))).astype(int)
    t0 = np.arange(n, dtype=float)
    model, oof = ml.train(X, y, S, t0, t0 + 5, ["s1", "s2"], ["a", "b"], keep=0.6, grid=(0.1, 10.0), embargo=5)
    assert 0.55 <= model["keep_share"] <= 0.65
    assert np.isfinite(oof).mean() > 0.95
    model |= {"version": "test-1", "market": "test"}
    ml.save(model, tmp_path / "m.json")
    back = ml.load(tmp_path / "m.json")
    hi = ml.apply_at_entry(back, {"a": 2.5, "b": 0.0}, "s1")
    lo = ml.apply_at_entry(back, {"a": -2.5, "b": None}, "s1")
    assert hi["take"] and not lo["take"] and hi["p"] > lo["p"] and lo["missing"] == ["b"]
    assert ml.apply_at_entry(back, {"a": 1.0, "b": 1.0}, "other") is None
    assert ml.load(tmp_path / "none.json") is None
    p = ml.predict(back, X[:5], S[:5])
    assert np.all((p > 0) & (p < 1))

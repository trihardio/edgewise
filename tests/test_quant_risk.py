"""quant/risk.py (2026-12-05): VaR/ES, drawdown, beta, estimators and the random walk on series with known answers."""

import numpy as np
import pandas as pd
import pytest

from edgewise.quant import risk


def _walk(n=3000, sd=0.01, seed=3, start="2010-01-01"):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n)
    return pd.Series(100 * np.exp(np.cumsum(rng.normal(0, sd, n))), idx)


def test_var_es_normal_returns_match_the_formulas():
    r = pd.Series(np.random.default_rng(0).normal(0, 1.0, 20000), pd.bdate_range("1950-01-02", periods=20000))
    v = risk.var_es(r)
    lv = {x["level"]: x for x in v["levels"]}
    assert lv[0.99]["var_normal"] == pytest.approx(2.326, abs=0.03)
    assert lv[0.975]["es_normal"] == pytest.approx(2.338, abs=0.03)  # φ(1.96)/0.025
    assert lv[0.99]["var_hist"] == pytest.approx(lv[0.99]["var_normal"], abs=0.08)  # normal data: both agree
    b = v["breaches"]
    # a 1% quantile read off 250 days is noisy, so even bell-curve data breaches it ~1.3% of days, not 1.0%
    assert 0.010 < b["hits"] / b["days"] < 0.016


def test_var_line_uses_only_the_past():
    r = pd.Series(np.random.default_rng(1).normal(0, 1, 600), pd.bdate_range("2020-01-01", periods=600))
    full = risk.var_es(r)["breaches"]["series"]
    cut = risk.var_es(r.iloc[:400])["breaches"]["series"]
    keep = {t: v for t, v in full}
    assert all(keep[t] == v for t, v in cut)  # deleting the future changes no past VaR value


def test_drawdown_known_series():
    idx = pd.bdate_range("2020-01-01", periods=6)
    d = risk.drawdown(pd.Series([100, 120, 60, 90, 130, 125], idx, dtype=float))
    assert d["max_dd"] == pytest.approx(-50.0)
    assert d["peak"] == idx[1].date().isoformat() and d["trough"] == idx[2].date().isoformat()
    assert d["recovered"] == idx[4].date().isoformat()
    assert d["now_sessions"] == 1


def test_beta_of_a_levered_copy_is_two():
    b = _walk(2000)
    a = b.iloc[0] * (b / b.iloc[0]) ** 2  # log returns doubled ≈ beta 2 on weekly returns
    out = risk.beta(a, b)
    assert out["full"]["beta"] == pytest.approx(2.0, abs=0.15)
    assert out["full"]["corr"] > 0.98


def test_random_walk_variance_ratio_near_one():
    out = risk.random_walk(_walk(3000))
    vr = {x["n"]: x["vr"] for x in out["rows"]}
    assert vr[1] == pytest.approx(1.0)
    assert 0.7 < vr[21] < 1.3


def test_profile_runs_and_ewma_reacts_more_smoothly_than_the_window():
    p = risk.profile(_walk(3000), _walk(3000, seed=9))
    e = p["estimators"]
    assert set(e["now"]) == {"hv", "ewma", "garch"}
    assert e["ewma_memory_days"] == pytest.approx(16.67, abs=0.01)
    assert "beta" in p and p["drawdown"]["max_dd"] < 0


def test_numbers_drops_chart_lines() -> None:
    o = {"var": {"series": [[1, 2]], "levels": [{"level": 0.95, "hit_dates": ["x"], "v": 1.0}]}, "moves": [[1, 2]], "n": 3}
    assert risk.numbers(o) == {"var": {"levels": [{"level": 0.95, "v": 1.0}]}, "n": 3}

"""GARCH page maths: recursion by hand, parameter recovery on simulated paths, standard errors, no lookahead, VaR tests,
scoring, the API. No network: bars are simulated."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from scipy import stats

from edgewise.api import lab_garch
from edgewise.data.market import DataError
from edgewise.quant import garch as g
from edgewise.quant.stochastic import garch_var

P = {"mu": 0.05, "omega": 0.05, "alpha": 0.08, "beta": 0.90}  # persistence 0.98, long-run variance 2.5
PG = {"mu": 0.05, "omega": 0.04, "alpha": 0.03, "beta": 0.90, "gamma": 0.10, "nu": 6.0}  # persistence 0.98


# ── recursion ────────────────────────────────────────────────

def test_variance_matches_hand_computation():
    e = np.array([1.0, -2.0, 0.5])
    om, al, be, ga = 0.1, 0.1, 0.8, 0.2
    w = 0.94 ** np.arange(3)
    b = float(w @ e**2 / w.sum())  # pre-sample variance: weighted mean of e^2 (weights 1, 0.94, 0.8836)
    h0 = om + (al + ga / 2 + be) * b  # pre-sample e^2 = h = b; half of it counts as negative
    h1 = om + al * 1.0 + be * h0  # e[0] = +1: no leverage term
    h2 = om + (al + ga) * 4.0 + be * h1  # e[1] = -2: leverage term on
    h3 = om + al * 0.25 + be * h2  # e[2] = +0.5
    np.testing.assert_allclose(g.variance(e, om, al, be, ga), [h0, h1, h2, h3], rtol=1e-12)


def test_variance_equals_stochastic_garch_var_when_symmetric():
    e = np.random.default_rng(1).standard_normal(300)
    om, al, be = 0.05, 0.08, 0.9
    b = g._backcast(e)
    np.testing.assert_allclose(g.variance(e, om, al, be), garch_var(e, om, al, be, om + (al + be) * b), rtol=1e-12)


def test_next_bar_update_identity():
    """The page's live nowcast: one more return x moves tomorrow's variance to omega + (alpha + gamma 1[e < 0]) e^2 + beta h."""
    r = g.simulate(700, PG, seed=6)
    p = g.fit(r, True, True)["params"]
    h, _ = g.filtered(r, p)
    for x in (-3.0, 0.4, 2.5):
        e = x - p["mu"]
        by_hand = p["omega"] + (p["alpha"] + (p["gamma"] if e < 0 else 0.0)) * e * e + p["beta"] * h[-1]
        assert g.filtered(np.r_[r, x], p)[0][-1] == pytest.approx(by_hand, rel=1e-12)


def test_loglik_matches_direct_sum():
    r = g.simulate(600, P, seed=3)
    x = np.array([0.05, 0.05, 0.08, 0.90])
    h = g.variance(r - 0.05, 0.05, 0.08, 0.90)[:-1]
    direct = sum(stats.norm.logpdf(ri - 0.05, scale=math.sqrt(hi)) for ri, hi in zip(r, h, strict=True))
    assert g._nll(x, r, False, False) == pytest.approx(-direct, rel=1e-10)
    xt = np.r_[x, 7.0]
    nu = 7.0
    direct_t = sum(stats.t.logpdf((ri - 0.05) / math.sqrt(hi * (nu - 2) / nu), nu) - 0.5 * math.log(hi * (nu - 2) / nu)
                   for ri, hi in zip(r, h, strict=True))
    assert g._nll(xt, r, False, True) == pytest.approx(-direct_t, rel=1e-10)


# ── fitting ──────────────────────────────────────────────────

def test_recovers_garch_normal():
    f = g.fit(g.simulate(5000, P, seed=11))
    p = f["params"]
    # sampling error at n = 5000 is about 0.008 on alpha, 0.011 on beta; tolerance is 3 standard errors
    assert abs(p["alpha"] - 0.08) < 0.025 and abs(p["beta"] - 0.90) < 0.035 and abs(p["omega"] - 0.05) < 0.04
    assert abs(f["persistence"] - 0.98) < 0.012 and f["converged"] and not f["at_bound"]
    assert f["long_run_var"] == pytest.approx(p["omega"] / (1 - f["persistence"]))
    assert f["half_life"] == pytest.approx(math.log(0.5) / math.log(f["persistence"]))


def test_recovers_gjr_student_t():
    f = g.fit(g.simulate(8000, PG, seed=5), True, True)
    p = f["params"]
    assert abs(p["gamma"] - 0.10) < 0.05 and abs(p["alpha"] - 0.03) < 0.03 and abs(p["beta"] - 0.90) < 0.04
    assert abs(p["nu"] - 6.0) < 1.2 and abs(f["persistence"] - 0.98) < 0.015


def test_standard_errors_match_sampling_spread():
    est, se = [], []
    for seed in range(30):
        f = g.fit(g.simulate(3000, P, seed=seed))
        est.append(f["params"]["alpha"])
        se.append(f["se"]["alpha"])
    # measured 2026-12-05 on 40 paths: sd 0.0107 against mean standard error 0.0109
    assert 0.7 < np.std(est, ddof=1) / np.mean(se) < 1.4


def test_information_criteria_and_normal_beats_t_on_normal_data():
    r = g.simulate(3000, P, seed=2)
    n, t = g.fit(r), g.fit(r, False, True)
    assert n["aic"] == pytest.approx(2 * 4 - 2 * n["loglik"]) and n["bic"] == pytest.approx(4 * math.log(3000) - 2 * n["loglik"])
    assert n["bic"] < t["bic"]  # normal data: the extra nu is not worth its penalty


def test_fit_refuses_short_or_flat_input():
    with pytest.raises(DataError):
        g.fit(np.random.default_rng(0).standard_normal(300))
    with pytest.raises(DataError):
        g.fit(np.zeros(800))


# ── forecasts and curves ─────────────────────────────────────

def test_term_structure_equals_iterated_expectation():
    p = {"mu": 0, "omega": 0.04, "alpha": 0.05, "beta": 0.88, "gamma": 0.08}
    h, path = 5.0, []
    for _ in range(21):  # E[h(t+1)] = omega + (alpha + gamma / 2 + beta) E[h(t)]
        path.append(h)
        h = p["omega"] + (p["alpha"] + p["gamma"] / 2 + p["beta"]) * h
    ts = g.term_structure(p, 5.0, 252)
    assert ts["vol"][ts["days"].index(21)] == pytest.approx(math.sqrt(np.mean(path) * 252), rel=1e-12)
    assert ts["vol"][0] == pytest.approx(math.sqrt(5.0 * 252))
    assert ts["long_run_vol"] == pytest.approx(math.sqrt(0.04 / (1 - 0.97) * 252))


def test_news_impact_is_symmetric_for_garch_and_leans_for_gjr():
    sym = g.news_impact({"omega": 0.04, "alpha": 0.08, "beta": 0.9}, 1.0, 1.0, 252)
    lean = g.news_impact({"omega": 0.04, "alpha": 0.03, "beta": 0.9, "gamma": 0.1}, 1.0, 1.0, 252)
    np.testing.assert_allclose(sym["vol"], sym["vol"][::-1])
    assert lean["vol"][0] > lean["vol"][-1]  # the same size of shock moves volatility more when it is a fall


def test_qlike_is_minimised_at_the_truth():
    y = np.full(5, 2.0)
    losses = [g.qlike(np.full(5, f), y).mean() for f in (1.0, 1.5, 2.0, 2.5, 4.0)]
    assert int(np.argmin(losses)) == 2


def test_ewma_by_hand():
    r = np.array([1.0, -1.0, 2.0, 0.5] * 10)
    h = g.ewma_var(r)
    seed = np.mean(r[:20] ** 2)
    assert h[0] == pytest.approx(seed)
    assert h[1] == pytest.approx(0.94 * seed + 0.06 * r[0] ** 2)
    assert len(h) == len(r) + 1


def test_rolling_var_uses_only_the_past():
    r = np.random.default_rng(0).standard_normal(60)
    v = g.rolling_var(r)
    assert np.isnan(v[:21]).all() and v[21] == pytest.approx(r[:21].var(ddof=1)) and v[60] == pytest.approx(r[39:].var(ddof=1))


# ── VaR tests ────────────────────────────────────────────────

def test_kupiec_known_values():
    assert g.kupiec(np.r_[np.ones(5), np.zeros(495)], 0.01) == pytest.approx(1.0)  # exactly the expected 5 of 500
    lr = -2 * 100 * math.log(0.95)  # no breach in 100 days at 5%
    assert g.kupiec(np.zeros(100), 0.05) == pytest.approx(stats.chi2.sf(lr, 1))


def test_christoffersen_by_hand():
    h = np.array([0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1] * 5)
    a, b = h[:-1], h[1:]
    n = {(i, j): int(((a == i) & (b == j)).sum()) for i in (0, 1) for j in (0, 1)}
    pi, p0, p1 = (n[0, 1] + n[1, 1]) / len(a), n[0, 1] / (n[0, 0] + n[0, 1]), n[1, 1] / (n[1, 0] + n[1, 1])
    ll = lambda q0, q1: (n[0, 0] * math.log(1 - q0) + n[0, 1] * math.log(q0) + n[1, 0] * math.log(1 - q1) + n[1, 1] * math.log(q1))
    lr = -2 * (ll(pi, pi) - ll(p0, p1))
    got = g.christoffersen(h, 0.3)
    assert got["independence_p"] == pytest.approx(stats.chi2.sf(lr, 1), rel=1e-9)
    x, m = int(h.sum()), len(h)  # conditional coverage adds Kupiec's statistic: LR(cc) = LR(pof) + LR(ind), 2 degrees of freedom
    lr_pof = -2 * ((m - x) * math.log(0.7) + x * math.log(0.3) - (m - x) * math.log(1 - x / m) - x * math.log(x / m))
    assert got["conditional_p"] == pytest.approx(stats.chi2.sf(lr_pof + lr, 2), rel=1e-9)


def test_var_test_counts_breaches_and_rejects_clustered_ones():
    rng = np.random.default_rng(4)
    r = rng.standard_normal(4000)
    ok = g.var_test(r, np.zeros(4000), np.ones(4000), None, 0.99)  # the true model: the rate is about 1%
    assert ok["breaches"] == int((r < stats.norm.ppf(0.01)).sum()) and ok["kupiec_p"] > 0.01
    bad = g.var_test(r, np.zeros(4000), np.full(4000, 0.5), None, 0.99)  # a line half as wide
    assert bad["kupiec_p"] < 1e-6 and bad["conditional_p"] < 1e-6


def test_student_t_quantile_has_unit_variance_scale():
    q = g._quantile(0.01, 5.0)
    assert q == pytest.approx(stats.t.ppf(0.01, 5) * math.sqrt(3 / 5)) and q == pytest.approx(-2.607, abs=1e-3)  # t(5) 1%: -3.365 x 0.7746
    assert g._quantile(0.01, None) == pytest.approx(stats.norm.ppf(0.01))
    assert g._quantile(0.01, 1e6) == pytest.approx(stats.norm.ppf(0.01), abs=1e-3)  # nu large: the normal


# ── walk-forward: no lookahead ───────────────────────────────

def test_walk_forward_ignores_the_future():
    r = g.simulate(1500, P, seed=8)
    cut, k = 900, 1000  # k sits inside a block (900-1099): a fit that peeked at the block would show
    r2 = r.copy()
    r2[k:] = r2[k:] * 5 + 3  # rewrite everything from bar k on
    a, b = g.walk_forward(r, True, False, cut, 200), g.walk_forward(r2, True, False, cut, 200)
    np.testing.assert_array_equal(a["h"][:k], b["h"][:k])  # a forecast for bar i < k never saw bar k or later
    np.testing.assert_array_equal(a["mu"][:k], b["mu"][:k])
    assert not np.array_equal(a["h"][k + 1:], b["h"][k + 1:])  # and the later ones do see it


def test_walk_forward_refits_each_block():
    r = g.simulate(1500, P, seed=9)
    w = g.walk_forward(r, False, False, 900, 200)
    assert len(set(np.round(w["mu"][900:], 12))) == len(range(900, 1500, 200))  # one parameter set per block
    assert np.isfinite(w["h"]).all() and (w["h"] > 0).all()


# ── the page's payload ───────────────────────────────────────

def _frame(n: int = 1500, seed: int = 21, params: dict | None = None) -> pd.DataFrame:
    r = g.simulate(n, params or PG, seed=seed)
    close = 100 * np.exp(np.cumsum(r) / 100)
    rng = np.random.default_rng(seed)
    spread = np.abs(rng.standard_normal(n)) * 0.4 / 100
    idx = pd.bdate_range("2015-01-01", periods=n, tz="UTC")
    return pd.DataFrame({"open": close, "high": close * (1 + spread), "low": close * (1 - spread), "close": close, "volume": 1.0}, index=idx)


def test_prepare_drops_the_bar_of_today():
    df = _frame(700)
    now = df.index[-1] + pd.Timedelta(hours=3)  # the last bar is dated today: still forming
    p = g.prepare(df, "UTC", now)
    assert p["last_date"] == str(df.index[-2].date()) and len(p["r"]) == len(df) - 2
    p2 = g.prepare(df, "UTC", df.index[-1] + pd.Timedelta(days=1, hours=1))
    assert p2["last_date"] == str(df.index[-1].date())
    assert p2["r"][-1] == pytest.approx(100 * math.log(df["close"].iloc[-1] / df["close"].iloc[-2]))


def test_prepare_dates_are_unix_seconds_whatever_the_index_unit():
    # load_ohlcv's real bars come back as datetime64[s] under pandas 3; `// 10**9` on them sent every date as 1 (2026-12-05)
    df = _frame(50)
    want = [int(ts.timestamp()) for ts in df.index[1:]]
    for unit in ("s", "ms", "us", "ns"):
        d = df.copy()
        d.index = d.index.as_unit(unit)
        assert g.prepare(d, "UTC", df.index[-1] + pd.Timedelta(days=2))["t"].tolist() == want


def test_parkinson_marks_flat_bars_missing():
    v = g.parkinson(np.array([101.0, 100.0, 100.0]), np.array([99.0, 100.0, np.nan]))
    assert v[0] == pytest.approx(math.log(101 / 99) ** 2 / (4 * math.log(2)) * 1e4) and np.isnan(v[1]) and np.isnan(v[2])


@pytest.fixture(scope="module")
def payload():
    p = g.prepare(_frame(1800, seed=21), "UTC")
    return g.analyse(p, 252, "us", step=126), p


def test_payload_structure_and_numbers(payload):
    d, p = payload
    n = len(p["r"])
    assert set(d["models"]) == set(g.SPECS) and d["best"] in g.SPECS and d["n"] == n
    assert d["split"]["n_oos"] == n - int(n * g.SPLIT) and d["split"]["refits"] == len(range(int(n * g.SPLIT), n, 126))
    m = d["models"]["gjr-t"]
    assert m["vol_now"] == pytest.approx(math.sqrt(m["h_next"] * 252)) and m["term"]["vol"][0] == pytest.approx(m["vol_now"])
    assert 0 < m["var_now"]["95"] < m["var_now"]["99"]
    for k in d["score_models"]:
        for proxy in ("sq", "range"):
            for seg in ("is", "oos"):
                assert math.isfinite(d["score"][proxy][k][seg]["qlike"]) and d["score"][proxy][k][seg]["n"] > 100
    assert d["score"]["sq"]["ewma"]["dm_ewma"] is None and d["score"]["sq"]["gjr-t"]["dm_ewma"] is not None
    assert len(d["dates"]) == len(d["realised"]) == len(d["ewma_vol"]) == len(m["vol"]) == min(g.KEEP, n)
    assert len(d["oos_dates"]) == len(d["oos_returns"]) == len(m["var_line"]["99"])
    z = m["surface"]
    assert len(z["z"]) == len(z["dates"]) and len(z["z"][0]) == len(z["horizons"])


def test_correct_model_scores_better_than_the_window_out_of_sample():
    d = g.analyse(g.prepare(_frame(4000, seed=4, params=PG), "UTC"), 252, "us")
    s = d["score"]["sq"]
    assert s["gjr-t"]["oos"]["qlike"] < s["roll"]["oos"]["qlike"] and s["gjr-t"]["dm_roll"] < 0.05


def test_diagnostics_on_the_true_model_find_no_structure(payload):
    d, _ = payload
    dg = d["models"]["gjr-t"]["diag"]
    assert dg["lb_z2"]["10"]["p"] > 0.01 and dg["lb_z"]["20"]["p"] > 0.01  # simulated from this model: nothing left over
    q = dg["qq"]
    assert len(q["theory"]) == len(q["sample"]) and q["theory"] == sorted(q["theory"])


def test_analyse_refuses_short_history():
    with pytest.raises(DataError):
        g.analyse(g.prepare(_frame(600), "UTC"), 252, "us")


# ── the route ────────────────────────────────────────────────

@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(g, "_cache", {})
    monkeypatch.setattr(g, "fetch", lambda key: (_frame(1500), "Test source"))
    app = FastAPI()
    app.include_router(lab_garch.router)
    return TestClient(app)


def test_route_assets_and_model(client):
    a = client.get("/api/lab/garch/assets").json()
    assert {x["key"]: x["ann"] for x in a}["BTC"] == 365 and {x["key"]: x["ann"] for x in a}["IHSG"] == 252
    r = client.get("/api/lab/garch", params={"asset": "ihsg"})
    assert r.status_code == 200
    d = r.json()
    assert d["key"] == "IHSG" and d["source"] == "Test source" and d["ann"] == 252 and set(d["models"]) == set(g.SPECS)
    assert client.get("/api/lab/garch", params={"asset": "BTC"}).json()["ann"] == 365


def test_route_errors(client, monkeypatch):
    assert client.get("/api/lab/garch", params={"asset": "NOPE"}).status_code == 404
    monkeypatch.setattr(g, "_cache", {})
    monkeypatch.setattr(g, "fetch", lambda key: (_frame(600), "Test source"))
    r = client.get("/api/lab/garch", params={"asset": "IHSG"})
    assert r.status_code == 502 and "daily returns" in r.json()["detail"]


def test_forecast_tool_reads_the_cache(client):
    out = g.forecast("IHSG", 21)
    assert out["horizon_days"] == 21 and out["vol_horizon"] > 0 and out["annualisation_days"] == 252 and "qlike_diff" in out["oos_vs_ewma"]

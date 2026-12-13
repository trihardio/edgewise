"""Quant -> Stochastic and Macro: the model maths on inputs with a known answer (no network), then the routes."""

from math import log, sqrt

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data.market import DataError
from edgewise.quant import macro, vol
from edgewise.quant import stochastic as st

TRUE = (2.0, 0.05, 0.6, -0.7, 0.04)  # kappa, theta, sigma, rho, v0: an index-like surface with a put skew


# ── Heston ───────────────────────────────────────────────────
def test_heston_collapses_to_black_scholes_when_volatility_is_not_random():
    """Vol of vol at its floor and variance already at its long-run level: every strike must price at that one vol."""
    p = (2.0, 0.04, 0.05, 0.0, 0.04)
    for t in (30 / 365, 0.25, 2.0):
        iv = st.heston_iv(np.array([-0.1, 0.0, 0.1]), t, p) * 100
        assert iv == pytest.approx(20.0, abs=0.05)
    assert st.heston_cf(np.array([0.0]), 1.0, *TRUE)[0] == pytest.approx(1.0)


def test_price_integral_and_density_integral_agree_and_the_density_is_a_fair_one():
    """Two independent Fourier integrals: the Lewis price, and the payoff averaged over the density. The density must
    also hold all the probability and price the forward itself (mean of price / forward = 1)."""
    for t in (7 / 365, 0.5, 2.0):
        x, f, c = st._cdf(t, TRUE)
        assert np.trapezoid(f, x) == pytest.approx(1.0, abs=2e-3) and np.trapezoid(f * np.exp(x), x) == pytest.approx(1.0, abs=2e-3)
        assert np.all(np.diff(c) >= 0) and c[-1] == pytest.approx(1.0)
        k = np.array([-1.5, 0.0, 1.5]) * sqrt(st.total_var(t, *TRUE))
        from_density = [np.trapezoid(np.maximum(np.exp(x) - np.exp(v), 0) * f, x) for v in k]
        assert st.heston_call(k, t, TRUE) == pytest.approx(from_density, abs=2e-5)


def surface(p=TRUE, spot=100.0, carry=0.03):
    """An option surface quoted by Heston itself, in the shape `vol.surface` returns."""
    grid = vol.GRID
    rows = []
    for dte in (30, 91, 182, 365):
        t = dte / 365
        fwd = spot * np.exp(carry * t)
        iv = st.heston_iv(np.log(grid * spot / fwd), t, p) * 100
        rows.append({"date": f"2027-01-{dte % 28 + 1:02d}", "dte": dte, "t": t, "fwd": float(fwd),
                     "iv": [None if not np.isfinite(v) else round(float(v), 3) for v in iv], "sig": []})
    return {"key": "TEST", "name": "Test index", "spot": spot, "fetched": 1795500000, "source": "test", "live": True,
            "moneyness": grid.tolist(), "sigma": vol.SIGMA_GRID.tolist(), "expiries": rows, "atm": [], "skew": None}


@pytest.fixture(scope="module")
def fitted():
    return st.heston(surface())


def test_calibration_recovers_the_surface_it_was_given(fitted):
    h = fitted
    assert h["fit"]["rmse"] < 0.1 < h["fit"]["flat_rmse"] and h["at_limit"] == []  # the smile is found; a flat vol misses it
    p = h["params"]
    assert p["v0"] == pytest.approx(TRUE[4], rel=0.1) and p["rho"] == pytest.approx(TRUE[3], abs=0.1)
    assert p["sigma"] == pytest.approx(TRUE[2], rel=0.25)
    assert h["vol_now"] == pytest.approx(20.0, abs=1.0) and h["half_life_days"] == pytest.approx(log(2) / p["kappa"] * 365)
    assert h["feller"] is bool(2 * p["kappa"] * p["theta"] >= p["sigma"] ** 2)


def test_density_surface_and_ranges_describe_one_distribution(fitted):
    h = fitted
    d, z = h["density"], np.array(h["density"]["z"])
    assert z.shape == (len(d["days"]), len(d["moneyness"])) and d["days"][0] == 7 and d["days"][-1] == 365
    mass = z.sum(axis=1) * (d["moneyness"][1] - d["moneyness"][0])  # % per 1% of spot x width in spot = probability
    assert 0.85 < mass[-1] <= 1.001 and mass[0] == pytest.approx(1.0, abs=0.01)  # the grid spans past 5% to 95% at a year
    assert z[0].max() > 3 * z[-1].max()  # a tall narrow ridge near today that flattens with the horizon
    for c in h["cone"]:
        assert c["p5"] < c["p25"] < c["p50"] < c["p75"] < c["p95"]
    c30 = next(c for c in h["cone"] if c["days"] == 30)
    assert c30["down10"] > c30["down10_flat"] and c30["up10"] < c30["up10_flat"]  # negative rho: falls cost more than a bell curve says
    with pytest.raises(DataError, match="Too few option quotes"):
        st.calibrate(st.smiles({**surface(), "expiries": surface()["expiries"][:1]}))


# ── GARCH ────────────────────────────────────────────────────
def garch_path(n=6000, omega=2e-6, alpha=0.10, beta=0.85, seed=3):
    rng = np.random.default_rng(seed)
    r, h = np.empty(n), omega / (1 - alpha - beta)
    for i in range(n):
        r[i] = sqrt(h) * rng.standard_normal()
        h = omega + alpha * r[i] ** 2 + beta * h
    return r


def test_garch_fit_recovers_its_parameters_and_never_looks_ahead():
    r = garch_path()
    g = st.fit_garch(r)
    assert g["alpha"] == pytest.approx(0.10, abs=0.03) and g["beta"] == pytest.approx(0.85, abs=0.05)
    assert g["long_run"] == pytest.approx(2e-6 / 0.05, rel=0.35)
    h = st.garch_var(r, g["omega"], g["alpha"], g["beta"], g["start"])
    later = r.copy()
    later[3000:] *= 5  # the future changes: the variance known at the close of bar 2999 must not
    assert np.array_equal(st.garch_var(later, g["omega"], g["alpha"], g["beta"], g["start"])[:3001], h[:3001]) and len(h) == len(r) + 1
    assert st.garch_forecast(h[-1], g, 1) == pytest.approx(h[-1])
    assert st.garch_forecast(h[-1], g, 100_000) == pytest.approx(g["long_run"], rel=0.01)  # far ahead: the long-run level
    o = st.garch_oos(r, 252)
    assert o["n"] == (6000 - 4200) // 21 and o["garch"] < o["naive"] and o["implied"] is None  # on its own data GARCH must win
    with pytest.raises(DataError, match="500 daily returns"):
        st.fit_garch(r[:100])


# ── jumps ────────────────────────────────────────────────────
def test_jump_fit_finds_jumps_that_exist_and_none_in_a_bell_curve():
    rng = np.random.default_rng(5)
    n = 8000
    calm = rng.normal(0.0004, 0.008, n)
    jumpy = calm + rng.poisson(0.05, n) * rng.normal(-0.01, 0.04, n)  # at most one jump on nearly every jump day
    j = st.fit_jumps(jumpy)
    assert 0.03 < j["lam"] < 0.08 and j["sj"] == pytest.approx(0.04, rel=0.25) and j["sig"] == pytest.approx(0.008, rel=0.15)
    assert j["loglik"] - j["loglik_normal"] > 100
    assert st.fit_jumps(calm)["loglik"] - st.fit_jumps(calm)["loglik_normal"] < 5  # nothing to find: no gain worth 3 parameters
    m, s = jumpy.mean(), jumpy.std()
    seen = (np.abs(jumpy - m) > 3 * s).mean()
    assert st.jump_tail(j, m, 3 * s) == pytest.approx(seen, rel=0.3) and seen > 5 * 0.0027  # the bell curve says 0.27%


# ── mean reversion ───────────────────────────────────────────
def ou_path(n=5000, b=0.97, mean=3.0, noise=0.05, seed=9):
    rng = np.random.default_rng(seed)
    x = np.empty(n)
    x[0] = mean
    for i in range(1, n):
        x[i] = mean + b * (x[i - 1] - mean) + noise * rng.standard_normal()
    return x


def test_ou_fit_forecast_and_out_of_sample_check():
    x = ou_path()
    o = st.fit_ou(x)
    assert o["half_life"] == pytest.approx(log(0.5) / log(0.97), rel=0.25) and o["mean"] == pytest.approx(3.0, abs=0.05)
    mid, sd = st.ou_forecast(4.0, o, np.array([1, 21, 5000]))
    assert 4.0 > mid[0] > mid[1] > mid[2] == pytest.approx(o["mean"], abs=1e-6) and sd[0] < sd[1] < sd[2]
    assert sd[2] == pytest.approx(o["noise"] / sqrt(1 - o["b"] ** 2))  # far ahead: the spread of the series itself
    check = st.ou_oos(x)
    assert check["ou"] < check["stay"] and check["n"] == (5000 - 3500 - 21 + 20) // 21
    with pytest.raises(DataError, match="does not revert"):
        st.fit_ou(np.cumsum(np.ones(400)))  # a straight trend has no mean to return to

    level = pd.Series(np.exp(x), index=pd.bdate_range("2007-01-01", periods=len(x)))
    m = st.mean_reversion(level)
    f = m["forecast"]
    assert len(f["mid"]) == 63 and f["mid"][0][0] > m["series"][-1][0]  # the path starts after the last real bar
    assert all(lo[1] < mid[1] < hi[1] for lo, mid, hi in zip(f["lo"], f["mid"], f["hi"], strict=True))
    assert m["in_21"] == f["mid"][20][1] or m["in_21"] == pytest.approx(f["mid"][20][1], abs=1e-3)


# ── payloads ─────────────────────────────────────────────────
def test_asset_models_payload_and_the_trading_year():
    r = garch_path(1600, seed=11)
    close = pd.Series(100 * np.exp(np.cumsum(r)), index=pd.bdate_range("2019-01-01", periods=1600))
    implied = pd.Series(18.0, index=close.index)
    m = st.asset_models(close, implied)
    g = m["garch"]
    assert m["ann"] == 252 and m["n"] == 1599 and g["implied"] == 18.0 and g["oos"]["implied"] is not None
    assert [t["days"] for t in g["term"]] == [1, 5, 10, 21, 42, 63] and g["term"][0]["vol"] == pytest.approx(g["vol_next"])
    assert 0.9 < g["persistence"] < 1 and len(g["series"]["garch"]) == 504
    assert [t["sd"] for t in m["jumps"]["tails"]] == [2, 3, 4, 5] and m["jumps"]["worst"] < 0
    daily = pd.Series(close.to_numpy(), index=pd.date_range("2019-01-01", periods=1600, freq="D"))
    assert st.asset_models(daily)["ann"] == 365 and st.asset_models(daily)["garch"]["implied"] is None  # weekends trade: crypto
    with pytest.raises(DataError, match="750 daily returns"):
        st.asset_models(close.iloc[:300])


def test_macro_board_uses_only_published_values():
    today = pd.Timestamp.today().normalize()
    idx = pd.date_range(today - pd.Timedelta(days=3000), today, freq="D")
    days = pd.Series(np.arange(len(idx), dtype=float), index=idx)  # each series = its own day count
    b = macro.board(fetch=lambda sid: days * (1000 if sid in ("WALCL", "WTREGEN") else 1))
    items = {i["key"]: i for i in b["items"]}
    assert set(items) == {"liquidity", "hy_oas", "baa", "real10y", "dollar", "slope_10y3m", "slope_10y2y",
                          "policy", "effr", "sofr", "funding_gap", "priced_1y"}  # Fed rows since D-189
    last_bday = pd.bdate_range(end=today, periods=1)[0]
    newest = float(days[last_bday])
    assert items["real10y"]["last"] == newest - 1 and items["dollar"]["last"] == newest - 7  # 1 and 7 days of lag
    assert items["slope_10y3m"]["last"] == 0 and items["real10y"]["chg_4w"] == 28 and items["real10y"]["chg_13w"] == 91
    assert items["liquidity"]["last"] == pytest.approx(-(newest - 1))  # (assets - Treasury account) cancel; minus reverse repo
    s = items["real10y"]["series"]
    assert len(s) <= 153 and s[-1] == [int(last_bday.timestamp()), newest - 1] and items["real10y"]["pos"] == 1.0


# ── routes ───────────────────────────────────────────────────
@pytest.fixture
def client():
    api._cache.clear()
    yield TestClient(api.app)
    api._cache.clear()


def test_stochastic_and_macro_routes(client, monkeypatch, fitted):
    monkeypatch.setattr(api.q_vol, "surface", lambda key: surface())
    monkeypatch.setattr(api.q_stoch, "heston", lambda s: fitted)
    h = client.get("/api/quant/heston", params={"asset": "btc"})
    assert h.status_code == 200 and set(h.json()) >= {"params", "fit", "density", "cone", "at_limit"}
    assert client.get("/api/quant/heston", params={"asset": "ZZZ"}).status_code == 404

    x = ou_path(1200)
    asked = []

    def closes(yahoo):
        asked.append(yahoo)
        if yahoo.startswith("^V"):
            return pd.Series(np.exp(x), index=pd.bdate_range("2020-01-01", periods=len(x)))
        return pd.Series(100 * np.exp(np.cumsum(garch_path(1200, seed=2))), index=pd.bdate_range("2020-01-01", periods=1200))
    monkeypatch.setattr(api.q_data, "closes", closes)
    m = client.get("/api/quant/models", params={"asset": "es"}).json()
    assert m["key"] == "ES" and m["implied_name"] == "VIX" and "^VIX" in asked and m["garch"]["implied"] is not None
    assert client.get("/api/quant/models", params={"asset": "XAU"}).json()["implied_name"] is None
    assert client.get("/api/quant/models", params={"asset": "ZZZ"}).status_code == 404
    r = client.get("/api/quant/meanrev", params={"index": "vvix"}).json()
    assert r["key"] == "VVIX" and "^VVIX" in asked and len(r["forecast"]["mid"]) == 63
    assert client.get("/api/quant/meanrev", params={"index": "SKEW"}).status_code == 404

    monkeypatch.setattr(api.q_macro, "board", lambda: {"asof": "2026-11-26", "items": []})
    assert client.get("/api/quant/macro").json() == {"asof": "2026-11-26", "items": []}

    def down():
        raise DataError("FRED DGS10 failed: timeout")
    api._cache.clear()
    monkeypatch.setattr(api.q_macro, "board", down)
    bad = client.get("/api/quant/macro")
    assert bad.status_code == 502 and "FRED" in bad.json()["detail"]  # a failed source is an error, never an empty chart

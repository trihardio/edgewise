"""Quant -> Models -> PCA: the decomposition on data with a known answer, the alignment rules, the bar-source
fallback and the routes. No network: bars are faked at `pca.closes`, `pca.load_ohlcv` and `rates.fetch`."""

import sys
import types

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from edgewise.api import lab_pca
from edgewise.data.market import DataError
from edgewise.quant import pca


def factor_data(n=12, t=20_000, var=(9.0, 4.0, 1.0), noise=0.3, seed=1):
    """T x N returns from three planted orthonormal loading vectors plus isotropic noise."""
    rng = np.random.default_rng(seed)
    q, _ = np.linalg.qr(rng.standard_normal((n, 3)))
    f = rng.standard_normal((t, 3)) * np.sqrt(var)
    return f @ q.T + noise * rng.standard_normal((t, n)), q


# ── the maths ────────────────────────────────────────────────
@pytest.mark.parametrize("method", ["corr", "cov"])
def test_eigen_decomposition_matches_numpy_svd(method):
    x, _ = factor_data(n=7, t=600)
    d = pca.decompose(x, method)
    z = x - x.mean(axis=0)
    if method == "corr":
        z = z / z.std(axis=0, ddof=1)
    _, s, vt = np.linalg.svd(z / np.sqrt(len(x) - 1), full_matrices=False)
    assert d["eig"] == pytest.approx(s**2, rel=1e-9)
    # the same axes up to sign
    assert np.abs(np.sum(d["vec"] * vt.T, axis=0)) == pytest.approx(np.ones(7), abs=1e-8)
    assert d["scores"].var(axis=0, ddof=1) == pytest.approx(d["eig"][:3], rel=1e-9)  # a score carries its eigenvalue
    assert d["eig"].sum() == pytest.approx(7.0 if method == "corr" else z.var(axis=0, ddof=1).sum())


def test_loading_sign_is_fixed_to_a_positive_largest_entry():
    x, _ = factor_data()
    for method in ("corr", "cov"):
        v = pca.decompose(x, method)["vec"]
        assert (v[np.abs(v).argmax(axis=0), np.arange(v.shape[1])] > 0).all()
        assert v.T @ v == pytest.approx(np.eye(v.shape[1]), abs=1e-9)  # still orthonormal


def test_recovers_planted_factors():
    x, q = factor_data()
    out = pca.analyse(pd.DataFrame(x, index=pd.bdate_range("2020-01-01", periods=len(x))), {}, "cov")
    load = np.array(out["loadings"])
    for k in range(3):
        assert abs(load[:, k] @ q[:, k]) > 0.995
    assert out["explained"][0] == pytest.approx(9 / (14 + 12 * 0.09), abs=0.01)  # 9 of 14 factor + 12 x 0.3^2 noise
    assert out["cumulative"][-1] == pytest.approx(1.0, abs=1e-4)
    assert out["noise"]["above"] == 3  # three real factors stand above the noise edge
    assert abs(out["ew_corr"]) <= 1


def test_marchenko_pastur_edge_formula_and_pure_noise():
    assert pca.mp_edge(25, 100) == pytest.approx(2.25)  # (1 + sqrt(1/4))^2
    for n, t in ((30, 1500), (40, 1000)):
        top = [pca.decompose(np.random.default_rng(s).standard_normal((t, n)), "corr")["eig"][0] for s in range(10)]
        edge = pca.mp_edge(n, t)
        assert max(top) < edge * 1.05  # measured over 40 seeds: at most 1.009 x the edge
        assert np.mean(top) < edge
    noise = pd.DataFrame(np.random.default_rng(3).standard_normal((1500, 30)), index=pd.bdate_range("2020", periods=1500))
    assert pca.analyse(noise, {}, "corr")["noise"]["above"] == 0


def test_absorption_ratio_windows_and_levels():
    rng = np.random.default_rng(5)
    one = rng.standard_normal((600, 1)) @ np.ones((1, 8)) + 0.3 * rng.standard_normal((600, 8))  # one factor
    flat = rng.standard_normal((600, 8))
    a = pca.absorption(one, "corr")
    assert [i for i, _ in a][:2] == [251, 256] and a[-1][0] == 599  # window ends every STEP rows, last row included
    assert min(s for _, s in a) > 0.8
    assert max(s for _, s in pca.absorption(flat, "corr")) < 0.25  # noise: close to 1/N plus the finite-sample bump
    assert pca.absorption(flat[:100], "corr") == []  # shorter than the window


def test_halves_and_curve_names_on_a_synthetic_curve():
    rng = np.random.default_rng(2)
    m = np.linspace(-1, 1, 10)  # maturity axis
    level, slope, curv = np.ones(10), m, 1 - 2 * m**2
    x = rng.standard_normal((900, 1)) * 6 * level + rng.standard_normal((900, 1)) * 3 * slope \
        + rng.standard_normal((900, 1)) * 1.5 * curv + 0.2 * rng.standard_normal((900, 10))
    out = pca.analyse(pd.DataFrame(x, index=pd.bdate_range("2020", periods=900)), {}, "cov", curve=True)
    assert out["pc_names"] == ["level", "slope", "curvature"]
    assert min(out["halves"]["cosine"]) > 0.95 and out["halves"]["split"] > out["first"]


def test_too_few_days_is_an_error():
    with pytest.raises(DataError, match="common days"):
        pca.analyse(pd.DataFrame(np.random.default_rng(0).standard_normal((30, 4))), {}, "corr")


# ── alignment: no forward fill ───────────────────────────────
def test_align_drops_a_missing_day_everywhere_and_counts_it():
    days = pd.bdate_range("2024-01-01", periods=10)
    a = pd.Series(np.arange(100.0, 110.0), index=days)
    b = pd.Series(np.arange(50.0, 60.0), index=days).drop(days[4])  # b has no close on day 4
    c = pd.Series(np.arange(10.0, 20.0) ** 1.5, index=days)
    ret, info = pca.align({"A": a, "B": b, "C": c})
    assert days[4] not in ret.index and len(ret) == 8  # 10 closes - 1 dropped - 1 lost to the first difference
    assert info["days_any"] == 10 and info["days_dropped"] == 1 and info["days_used"] == 8
    assert ret.loc[days[5], "A"] == pytest.approx(100 * np.log(a[days[5]] / a[days[3]]))  # spans the gap, not filled


def test_align_leaves_out_a_late_listing_and_a_flat_series():
    days = pd.bdate_range("2024-01-01", periods=200)
    rng = np.random.default_rng(0)
    full = {k: pd.Series(100 * np.exp(np.cumsum(0.01 * rng.standard_normal(200))), index=days) for k in "ABC"}
    full["LATE"] = full["A"].iloc[120:] * 1.1
    full["FLAT"] = pd.Series(5.0, index=days)
    ret, info = pca.align(full, min_cover=0.99)
    assert list(ret.columns) == ["A", "B", "C"] and len(ret) == 199
    assert {x["symbol"] for x in info["left_out"]} == {"LATE", "FLAT"}
    with pytest.raises(DataError, match="at least 3"):
        pca.align({"A": full["A"], "B": full["B"]})


def test_curve_changes_take_the_change_before_dropping_holes(monkeypatch):
    from edgewise.quant import rates

    days = pd.bdate_range(pd.Timestamp.now(tz="UTC").tz_localize(None).normalize() - pd.Timedelta(days=30), periods=8)
    raw = pd.DataFrame({src: np.linspace(4.0, 4.2, 8) for src, _ in rates.MATURITIES}, index=days)
    raw.loc[days[3], "5 Yr"] = np.nan  # one maturity missing one day
    monkeypatch.setattr(rates, "fetch", lambda *a, **k: raw)
    ch, info = pca.curve_changes()
    assert "1M" not in ch.columns and days[3] not in ch.index and days[4] not in ch.index  # both affected changes go
    assert len(ch) == 5 and info["days_dropped"] == 2
    assert ch.iloc[0, 0] == pytest.approx((4.2 - 4.0) / 7 * 100)  # basis points


# ── symbols and bar sources ──────────────────────────────────
def test_check_symbol_accepts_venues_and_refuses_files():
    assert pca.check_symbol(" idx:bbri ") == "IDX:BBRI"
    assert pca.check_symbol("COMEX:GC1!") == "COMEX:GC1!" and pca.check_symbol("BINANCE:BTCUSDT")
    for bad in ("CSV:/etc/passwd", "SYNTH:demo", "BBRI", "IDX:BB RI", "IDX:" + "A" * 30, "FOO:BAR", ""):
        with pytest.raises(ValueError):
            pca.check_symbol(bad)


def _fake_free(monkeypatch):
    bars = pd.DataFrame({"close": [1.0, 2.0]}, index=pd.to_datetime(["2024-01-02", "2024-01-03"], utc=True))
    monkeypatch.setattr(pca, "load_ohlcv", lambda *a, **k: bars)
    return bars


def _use_lse(monkeypatch, module):
    """Put a fake (or None: missing) in place of edgewise.data.lse. Once another test imported the real module,
    `from edgewise.data import lse` reads the package attribute before sys.modules, so both are replaced."""
    import edgewise.data as data_pkg

    monkeypatch.setitem(sys.modules, "edgewise.data.lse", module)
    if module is None:
        monkeypatch.delattr(data_pkg, "lse", raising=False)
    else:
        monkeypatch.setattr(data_pkg, "lse", module, raising=False)


def test_bars_fall_back_to_the_free_source_without_lse(monkeypatch):
    bars = _fake_free(monkeypatch)
    _use_lse(monkeypatch, None)  # the module is missing: import raises
    assert pca._bars("BINANCE:BTCUSDT", "2024-01-01", "2024-02-01") == (bars, "Binance")
    assert pca._bars("IDX:BBRI", "2024-01-01", "2024-02-01")[1] == "Yahoo Finance"
    lse = types.ModuleType("edgewise.data.lse")
    lse.available = lambda: False  # no key
    _use_lse(monkeypatch, lse)
    assert pca._bars("IDX:BBRI", "2024-01-01", "2024-02-01")[0] is bars


def test_bars_use_lse_when_keyed_and_fall_back_when_it_fails(monkeypatch):
    bars = _fake_free(monkeypatch)
    mine = pd.DataFrame({"close": [9.0, 9.5]}, index=bars.index)
    lse = types.ModuleType("edgewise.data.lse")
    lse.available = lambda: True
    lse.bars = lambda symbol, tf, start=None, end=None, limit=None: (mine, "LSE Data")
    _use_lse(monkeypatch, lse)
    assert pca._bars("IDX:BBRI", "2024-01-01", "2024-02-01") == (mine, "LSE Data")

    def boom(*a, **k):
        raise DataError("no such symbol")

    lse.bars = boom
    assert pca._bars("IDX:BBRI", "2024-01-01", "2024-02-01")[0] is bars


# ── routes ───────────────────────────────────────────────────
@pytest.fixture
def client(monkeypatch):
    """A tiny app with the router; every symbol gets 400 business days of a one-factor random walk."""
    days = pd.bdate_range("2023-01-02", periods=400)
    market = np.random.default_rng(0).standard_normal(400) * 0.01
    calls: list[str] = []

    def fake(symbol: str):
        calls.append(symbol)
        if symbol.endswith("NOBARS"):
            raise DataError(f"no data for {symbol}")
        rng = np.random.default_rng(abs(hash(symbol)) % 2**32)
        px = 100 * np.exp(np.cumsum(market + 0.01 * rng.standard_normal(400)))
        return pd.Series(px, index=days), "Test source"

    monkeypatch.setattr(pca, "closes", fake)
    lab_pca._kept.clear()
    app = FastAPI()
    app.include_router(lab_pca.router)
    c = TestClient(app)
    c.calls = calls  # type: ignore[attr-defined]
    return c


def test_datasets_route_lists_every_dataset_with_symbols(client):
    r = client.get("/api/lab/pca/datasets").json()
    assert [d["key"] for d in r] == ["idx", "us", "crypto", "cross", "curve"]
    assert r[0]["method"] == "corr" and r[4]["method"] == "cov"
    assert all(d["assets"] and d["note"] for d in r)
    assert "IDX:BBRI" in [a["symbol"] for a in r[0]["assets"]]


def test_run_route_shape_and_cache(client):
    r = client.get("/api/lab/pca/run", params={"dataset": "crypto", "method": "corr"})
    assert r.status_code == 200
    j = r.json()
    assert j["n_assets"] == 10 and j["n_days"] == 399 and j["sources"] == ["Test source"]
    assert len(j["scores"]) == len(j["dates"]) == 399 and len(j["loadings"]) == 10 and len(j["loadings"][0]) == 3
    assert sum(j["explained"]) == pytest.approx(1.0, abs=1e-3) and j["explained"][0] > 0.5  # a one-factor world
    assert j["noise"]["above"] >= 1 and j["absorption"]["window"] == 252 and j["absorption"]["pc1"]
    assert j["dropped"] == {"days_any": 400, "days_used": 399, "days_dropped": 0, "left_out": [], "sources": ["Test source"]}
    n = len(client.calls)
    assert client.get("/api/lab/pca/run", params={"dataset": "crypto", "method": "corr"}).json() == j
    assert len(client.calls) == n  # the second answer came from memory
    assert client.get("/api/lab/pca/run", params={"dataset": "crypto", "method": "cov"}).status_code == 200


def test_run_route_refuses_bad_input_and_names_a_stock_without_bars(client, monkeypatch):
    assert client.get("/api/lab/pca/run", params={"dataset": "zzz"}).status_code == 422  # unknown dataset
    assert client.get("/api/lab/pca/run", params={"dataset": "idx", "method": "svd"}).status_code == 422
    assert client.get("/api/lab/pca/run", params={"dataset": "../x"}).status_code == 422
    j = client.get("/api/lab/pca/run", params={"dataset": "idx"}).json()
    assert j["n_assets"] == 45 and j["dropped"]["left_out"] == []
    spec = {"label": "T", "method": "corr", "cover": 0.99, "note": "", "assets": [(f"IDX:S{i}", f"S{i}") for i in range(5)] + [("IDX:NOBARS", "X")]}
    monkeypatch.setattr(pca, "baskets", lambda: {"tt": spec})
    j = client.get("/api/lab/pca/run", params={"dataset": "tt"}).json()
    assert j["n_assets"] == 5 and [x["symbol"] for x in j["dropped"]["left_out"]] == ["IDX:NOBARS"]


def test_three_route(client):
    q = {"symbols": "IDX:BBCA,idx:bbri,BINANCE:BTCUSDT", "method": "corr"}
    j = client.get("/api/lab/pca/three", params=q).json()
    assert j["n_assets"] == 3 and len(j["coords"]) == j["n_days"] and len(j["coords"][0]) == 3
    assert j["cumulative"][2] == pytest.approx(1.0, abs=1e-3) and j["dataset"] == "three"
    n = len(client.calls)
    client.get("/api/lab/pca/three", params={**q, "symbols": "IDX:BBRI,IDX:BBCA,BINANCE:BTCUSDT"})  # same set, other order: new key
    assert len(client.calls) == n + 3
    for bad in ("CSV:/etc/passwd,IDX:BBCA,IDX:BBRI", "IDX:BBCA,IDX:BBCA,IDX:BBRI", "IDX:BBCA,IDX:BBRI", "a,b,c"):
        assert client.get("/api/lab/pca/three", params={"symbols": bad}).status_code == 422
    r = client.get("/api/lab/pca/three", params={"symbols": "IDX:BBCA,IDX:BBRI,IDX:NOBARS"})
    assert r.status_code == 404 and "NOBARS" in r.json()["detail"]


def test_curve_route_and_a_failing_source(client, monkeypatch):
    rng = np.random.default_rng(4)
    days = pd.bdate_range("2023-01-02", periods=400)
    lv = rng.standard_normal((400, 1)) * 5
    ch = pd.DataFrame(lv + rng.standard_normal((400, 10)), index=days, columns=[a for a, _ in pca.curve_assets()])
    monkeypatch.setattr(pca, "curve_changes", lambda: (ch, {"days_any": 401, "days_used": 400, "days_dropped": 0, "left_out": []}))
    j = client.get("/api/lab/pca/run", params={"dataset": "curve", "method": "cov"}).json()
    assert j["unit"] == "basis points" and j["sources"] == ["US Treasury"] and len(j["pc_names"]) == 3

    def down():
        raise RuntimeError("treasury.gov is down")

    monkeypatch.setattr(pca, "curve_changes", down)
    lab_pca._kept.clear()
    r = client.get("/api/lab/pca/run", params={"dataset": "curve", "method": "corr"})
    assert r.status_code == 502 and "treasury.gov is down" in r.json()["detail"]

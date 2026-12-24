import json
import subprocess
import threading
import time

import numpy as np
import pandas as pd
import pytest
import yaml
from fastapi import FastAPI
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma.backtest import montecarlo, report, service
from lemma.core.jsonsafe import sanitize
from lemma.data.market import DataError, SourceDown

SPEC = "strategies/examples/ema-pullback.yaml"
BT_ID = "ema-pullback-example__SYNTH-demo__4h"


@pytest.fixture
def client():
    api._cache.clear()
    yield TestClient(api.app)
    api._cache.clear()


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """Send vault report, trades CSV, chart and saved JSON to a temp dir, not the repo."""
    monkeypatch.setattr(report, "VAULT_BT", tmp_path / "vault")
    monkeypatch.setattr(report, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(service, "API_RESULTS", tmp_path / "api")
    return tmp_path


def strict(text: str):
    """Parse JSON, failing on the NaN / Infinity literals that browsers cannot parse."""
    def boom(token):
        raise AssertionError(f"non-finite JSON literal {token}")
    return json.loads(text, parse_constant=boom)


def ohlcv(closes, start="2024-01-01"):
    idx = pd.date_range(start, periods=len(closes), freq="1D", tz="UTC")
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": 1.0})


# ── helpers ──────────────────────────────────────────────────
def test_sanitize_makes_strict_json():
    out = sanitize({"nan": float("nan"), "inf": float("inf"), "n": np.float64("nan"), "i": np.int64(3),
                    "b": np.bool_(True), "t": pd.Timestamp("2024-01-01", tz="UTC"), "nat": pd.NaT,
                    "l": [(1, float("-inf"))], 5: "k"})
    assert out == {"nan": None, "inf": None, "n": None, "i": 3, "b": True, "t": 1704067200,
                   "nat": None, "l": [[1, None]], "5": "k"}
    json.dumps(out, allow_nan=False)


def test_ttl_cache_hits_then_expires():
    api._cache.clear()
    calls = []
    for ttl in (60, 60, 0):
        api._cached("k", ttl, lambda: calls.append(1) or len(calls))
    assert len(calls) == 2  # second call hit the cache, the ttl=0 call refetched
    api._cache.clear()


# ── meta / health ────────────────────────────────────────────
def test_meta_shape(client):
    r = client.get("/api/meta")
    assert r.status_code == 200
    m = strict(r.text)
    assert m["name"] == yaml.safe_load((api.ROOT / "config/settings.yaml").read_text())["app"]["name"]
    assert m["execution"] == {"mode": "paper", "live_enabled": False}
    assert m["timeframes"] == ["1m", "3m", "5m", "15m", "30m", "1h", "2h", "3h", "4h", "1d", "1w"]  # TradingView's row
    assert set(m["markets"]) == {"idx", "us", "crypto", "forex", "commodity"}
    assert m["markets"]["idx"]["lot_size"] == 100 and m["markets"]["crypto"]["lot_size"] == 0
    assert set(m["markets"]["crypto"]) == {"name", "tz", "currency", "lot_size"}
    assert set(m["risk"]) == {"account", "position"} and "min_trades" in m["gates"]
    markets = yaml.safe_load((api.ROOT / "config/markets.yaml").read_text())
    assert m["watchlist"] == api._watchlist(markets) and m["watchlist"]  # whatever the owner's lists are
    assert all(set(w) == {"symbol", "market", "ticker"} and w["symbol"].endswith(w["ticker"]) for w in m["watchlist"])


# ── candles ──────────────────────────────────────────────────
def test_candles_count_and_ascending_times(client):
    r = client.get("/api/candles", params={"symbol": "SYNTH:demo", "tf": "4h", "bars": 120})
    assert r.status_code == 200
    body = strict(r.text)
    assert (body["symbol"], body["tf"], body["source"]) == ("SYNTH:demo", "4h", "synthetic")
    c = body["candles"]
    assert len(c) == 120
    assert all(set(x) == {"t", "o", "h", "l", "c", "v"} for x in c)
    times = [x["t"] for x in c]
    assert times == sorted(times) and len(set(times)) == 120
    assert all(isinstance(t, int) for t in times)
    assert all(x["l"] <= min(x["o"], x["c"]) and x["h"] >= max(x["o"], x["c"]) for x in c)


@pytest.mark.parametrize("params", [
    {"symbol": "SYNTH:demo", "bars": 10},
    {"symbol": "SYNTH:demo", "bars": 5000},
    {"symbol": "SYNTH:demo", "tf": "2m"},
    {"symbol": "CSV:/etc/passwd"},
    {"symbol": "BINANCE:BTCUSDT/../x y"},
    {"symbol": "NOPE:AAPL"},
    {"symbol": "AAPL"},
])
def test_candles_rejects_bad_input(client, params):
    r = client.get("/api/candles", params=params)
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], str)


def test_candles_asks_provider_for_enough_history_and_caches(client, monkeypatch):
    calls = []

    def fake(symbol, tf, start=None, end=None):
        calls.append((symbol, tf, start))
        return ohlcv(range(1, 701))

    monkeypatch.setattr(api, "load_ohlcv", fake)
    for _ in range(2):
        r = client.get("/api/candles", params={"symbol": "BINANCE:BTCUSDT", "tf": "4h", "bars": 500})
        assert r.status_code == 200 and len(r.json()["candles"]) == 500
        assert r.json()["source"] == "binance"
    assert len(calls) == 1  # second request served from the 30 s cache
    days = (pd.Timestamp.now(tz="UTC").normalize() - pd.Timestamp(calls[0][2], tz="UTC")).days
    assert 83 < days < 120  # 500 bars of 4h is ~83 days, plus margin

    api._cache.clear()
    calls.clear()
    client.get("/api/candles", params={"symbol": "IDX:BBRI", "tf": "4h", "bars": 2000})
    days = (pd.Timestamp.now(tz="UTC").normalize() - pd.Timestamp(calls[0][2], tz="UTC")).days
    assert 700 < days <= 730  # clamped to what yfinance serves for hourly data
    # yfinance reads the date as midnight in the exchange's zone (Jakarta, UTC+7): that instant must still be inside
    # its 730-day hourly window, or it refuses the whole request and older 4h pages come back empty (ALII, 2026-11-28)
    first = pd.Timestamp(calls[0][2], tz="Asia/Jakarta")
    assert pd.Timestamp.now(tz="UTC") - first < pd.Timedelta(days=730)


def test_candles_end_pages_back_without_gaps_or_overlap(client):
    live = client.get("/api/candles", params={"symbol": "SYNTH:demo", "tf": "4h", "bars": 120}).json()["candles"]
    end = live[0]["t"]
    r = client.get("/api/candles", params={"symbol": "SYNTH:demo", "tf": "4h", "bars": 120, "end": end})
    assert r.status_code == 200
    older = strict(r.text)["candles"]
    assert len(older) == 120 and all(x["t"] < end for x in older)
    assert end - older[-1]["t"] == 4 * 3600  # the page ends on the bar right before the live window
    r = client.get("/api/candles", params={"symbol": "SYNTH:demo", "tf": "4h", "end": 0})
    assert r.status_code == 200 and r.json()["candles"] == []  # before the series starts


def test_candles_end_is_empty_past_provider_history(client, monkeypatch):
    calls = []

    def fake(symbol, tf, start=None, end=None):
        calls.append((start, end))
        if symbol == "IDX:NEW":
            raise DataError("no data from yfinance for NEW.JK 1d")
        return ohlcv(range(1, 701), start="2023-01-01")

    monkeypatch.setattr(api, "load_ohlcv", fake)
    three_years_ago = int(pd.Timestamp.now(tz="UTC").timestamp()) - 3 * 365 * 86_400
    r = client.get("/api/candles", params={"symbol": "IDX:BBRI", "tf": "1h", "end": three_years_ago})
    assert r.status_code == 200 and r.json()["candles"] == [] and calls == []  # yfinance has no hourly bars then

    r = client.get("/api/candles", params={"symbol": "IDX:NEW", "tf": "1d", "end": three_years_ago})
    assert r.status_code == 200 and r.json()["candles"] == []  # before the listing: no bars, not a 502

    cut = int(pd.Timestamp("2024-06-01", tz="UTC").timestamp())
    r = client.get("/api/candles", params={"symbol": "BINANCE:BTCUSDT", "tf": "1d", "bars": 50, "end": cut})
    c = r.json()["candles"]
    assert len(c) == 50 and c[-1]["t"] < cut
    assert calls[-1][1] == "2024-06-02"  # whole days to the loader, cut to `end` here


def test_candles_provider_failure_is_502_sentence(client, monkeypatch):
    def fail(*a, **k):
        raise DataError("no data from binance for BTC/USDT 4h")

    monkeypatch.setattr(api, "load_ohlcv", fail)
    r = client.get("/api/candles", params={"symbol": "BINANCE:BTCUSDT"})
    assert r.status_code == 502
    assert "BINANCE:BTCUSDT" in r.json()["detail"] and "Traceback" not in r.text


# ── quotes ───────────────────────────────────────────────────
def test_quotes_per_symbol_errors_and_cache(client, monkeypatch):
    calls = []

    def fake(symbol, tf, start=None, end=None):
        calls.append(symbol)
        if symbol == "IDX:FAIL":
            raise DataError("no data from yfinance for FAIL.JK 1d")
        return ohlcv([10, 11])

    monkeypatch.setattr(api, "load_ohlcv", fake)
    r = client.get("/api/quotes", params={"symbols": "IDX:BBRI, IDX:FAIL ,CSV:x,IDX:BBRI"})
    assert r.status_code == 200
    q = {x["symbol"]: x for x in strict(r.text)["quotes"]}
    assert list(q) == ["IDX:BBRI", "IDX:FAIL", "CSV:x"]  # duplicates dropped, order kept
    ok = q["IDX:BBRI"]
    assert (ok["last"], ok["prev_close"], ok["change"], ok["change_pct"]) == (11, 10, 1, 10)
    assert ok["error"] is None and isinstance(ok["t"], int)
    for bad in ("IDX:FAIL", "CSV:x"):
        assert q[bad]["error"] and q[bad]["last"] is None
    client.get("/api/quotes", params={"symbols": "IDX:BBRI"})
    assert calls.count("IDX:BBRI") == 1  # 60 s cache


def test_quote_of_a_stock_that_stopped_trading_is_its_last_price(client, monkeypatch):
    spans = []

    def fake(symbol, tf, start=None, end=None):
        spans.append(start)
        if symbol == "IDX:GONE":
            raise DataError("no data from yfinance for GONE.JK 1d")
        if symbol == "IDX:DOWN":
            raise SourceDown("Yahoo refused")
        return ohlcv([10, 11]) if len(spans) > 1 else ohlcv([10, 11]).iloc[:0]

    monkeypatch.setattr(api, "load_ohlcv", fake)
    old = client.get("/api/quotes", params={"symbols": "IDX:COAL"}).json()["quotes"][0]
    assert (old["last"], old["error"]) == (11, None) and spans[1] < spans[0]
    dead = client.get("/api/quotes", params={"symbols": "IDX:GONE"}).json()["quotes"][0]
    assert dead["last"] is None and dead["error"].startswith("No price for IDX:GONE in the last 400 days.")
    client.get("/api/quotes", params={"symbols": "IDX:GONE"})
    assert len(spans) == 4  # two spans each, and the answer is kept
    assert "Yahoo refused" in client.get("/api/quotes", params={"symbols": "IDX:DOWN"}).json()["quotes"][0]["error"] and len(spans) == 5


@pytest.mark.parametrize("symbols", ["", " , ", ",".join(f"US:S{i}" for i in range(51))])
def test_quotes_rejects_empty_or_huge_lists(client, symbols):
    assert client.get("/api/quotes", params={"symbols": symbols}).status_code == 422


# ── strategies ───────────────────────────────────────────────
def test_strategies_list(client):
    rows = client.get("/api/strategies").json()["strategies"]
    by_path = {r["path"]: r for r in rows}
    assert {k: by_path[SPEC][k] for k in ("path", "name", "market", "symbols", "timeframe", "status")} == {
        "path": SPEC, "name": "EMA Pullback (example)", "market": "crypto",
        "symbols": ["BINANCE:BTCUSDT"], "timeframe": "4h", "status": "idea"}  # more fields: tests/test_catalog.py
    assert not any("_template" in p for p in by_path)


# ── backtests ────────────────────────────────────────────────
def test_backtest_roundtrip(client, sandbox):
    assert client.get("/api/backtests").json() == {"backtests": []}
    r = client.post("/api/backtests", json={"spec": SPEC, "symbol": "SYNTH:demo"})
    assert r.status_code == 200, r.text
    full = strict(r.text)  # no NaN / Infinity anywhere
    assert full["id"] == BT_ID and full["synthetic"] is True and full["tf"] == "4h"
    assert full["verdict"] in {"forward-test", "iterate", "reject"}
    assert full["gates_total"] == len(full["gates"]) >= 5
    assert full["gates_passed"] == sum(g["pass"] for g in full["gates"].values())
    assert set(full["stats"]) == {"all", "is", "oos", "x2"}
    assert {"threshold", "value", "pass"} == set(full["gates"]["min_trades"])
    assert full["oos_frac"] == 0.3 and isinstance(full["cut"], int)
    assert set(full["costs"]) == {"buy_fee_pct", "sell_fee_pct", "slippage_bps", "lot_size", "funding_pct_8h", "slippage_ticks"}
    eq = full["equity"]
    assert 0 < len(eq) <= 1500 and eq[0].keys() == {"t", "v"}
    assert [p["t"] for p in eq] == sorted(p["t"] for p in eq)
    t = full["trades"]
    assert len(t) > 0
    from lemma.backtest.engine import R_LEVELS
    assert set(t[0]) == {"entry_time", "exit_time", "side", "entry", "exit", "stop", "target", "qty",
                         "pnl", "r", "bars", "reason", "score", "mfe_r", "mae_r",
                         "funding", "partials", "exit_stop", *(f"bars_{k}r" for k in R_LEVELS)}
    assert isinstance(t[0]["entry_time"], int)
    # the vault report and the saved result went to the sandbox, nowhere else
    assert list((sandbox / "vault").glob("*.md")) and full["report"].startswith(str(sandbox))
    assert (sandbox / "api" / f"{BT_ID}.json").is_file()

    rows = client.get("/api/backtests").json()["backtests"]
    assert [x["id"] for x in rows] == [BT_ID]
    assert set(rows[0]) == set(service.SUMMARY_KEYS)
    assert rows[0]["gates_passed"] == full["gates_passed"] and rows[0]["synthetic"] is True
    served = client.get(f"/api/backtests/{BT_ID}").json()
    assert isinstance(served.pop("targets"), list) and served == full   # + the strategy's own targets, measured on serve

    again = client.post("/api/backtests", json={"spec": SPEC, "symbol": "SYNTH:demo"}).json()
    assert again["id"] == BT_ID and len(client.get("/api/backtests").json()["backtests"]) == 1


def test_backtest_monte_carlo(client, sandbox):
    full = client.post("/api/backtests", json={"spec": SPEC, "symbol": "SYNTH:demo"}).json()
    oos = [t for t in full["trades"] if t["entry_time"] >= full["cut"]]
    r = client.get(f"/api/backtests/{BT_ID}/monte-carlo", params={"runs": 500})
    assert r.status_code == 200, r.text
    mc = strict(r.text)
    n = len(oos)
    assert mc["scope"] == "oos" and mc["trades"] == n and mc["runs"] == 500 and mc["synthetic"] is True
    assert mc["risk_from"] == SPEC and mc["risk_pct"] > 0
    assert all(len(v) == n + 1 for v in mc["bands"].values())
    assert len(mc["paths"]) == 120 and all(len(p) == n + 1 and p[0] == 0 for p in mc["paths"])
    risk = yaml.safe_load((api.ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
    assert [lv["pct"] for lv in mc["levels"]] == [risk["account"]["drawdown_halt_pct"],
                                                 risk["backtest_gates"]["max_drawdown_pct"], mc["dd"]["limit"]]
    assert all(0 <= lv["hit_pct"] <= 100 for lv in mc["levels"])
    assert len(mc["points"]) == 500
    assert mc["dd"]["p50"] <= mc["dd"]["p95"] and mc["dd"]["pass"] == (mc["dd"]["p95"] <= mc["dd"]["limit"])
    assert mc["real"]["path"][-1] == pytest.approx(mc["real"]["final"], abs=1e-3)
    assert client.get(f"/api/backtests/{BT_ID}/monte-carlo?scope=all&runs=500").json()["trades"] == len(full["trades"])
    assert client.get("/api/backtests/nope/monte-carlo").status_code == 404
    assert client.get(f"/api/backtests/{BT_ID}/monte-carlo?scope=x").status_code == 422
    assert client.get(f"/api/backtests/{BT_ID}/monte-carlo?runs=5").status_code == 422


def test_backtest_list_is_newest_first(client, sandbox):
    api_dir = sandbox / "api"
    api_dir.mkdir()
    for name, ran in (("old", 100), ("new", 300), ("mid", 200)):
        row = {k: None for k in service.SUMMARY_KEYS} | {"id": name, "ran_at": ran}
        (api_dir / f"{name}.json").write_text(json.dumps(row))
    (api_dir / "broken.json").write_text("{not json")
    ids = [x["id"] for x in client.get("/api/backtests").json()["backtests"]]
    assert ids == ["new", "mid", "old"]


@pytest.mark.parametrize("spec", [
    "../../etc/passwd", "/etc/passwd", "strategies/../pyproject.toml", "strategies/_template.yaml",
    "strategies/examples", "strategies/examples/nope.yaml", "strategies/examples/ema-pullback.yml",
    "README.md", "", "strategies/examples/ema-pullback.yaml\u0000.txt"])
def test_backtest_refuses_paths_outside_strategies(client, sandbox, spec):
    r = client.post("/api/backtests", json={"spec": spec, "symbol": "SYNTH:demo"})
    assert r.status_code == 400
    assert "inside strategies/" in r.json()["detail"]
    assert not (sandbox / "vault").exists() and not (sandbox / "api").exists()


def test_backtest_refuses_symlink_escape(client, sandbox, monkeypatch):
    (sandbox / "strategies").mkdir()
    (sandbox / "outside.yaml").write_text((api.ROOT / SPEC).read_text())
    (sandbox / "strategies" / "evil.yaml").symlink_to(sandbox / "outside.yaml")
    monkeypatch.setattr(api, "ROOT", sandbox)
    r = client.post("/api/backtests", json={"spec": "strategies/evil.yaml", "symbol": "SYNTH:demo"})
    assert r.status_code == 400


def test_backtest_bad_strategy_file_is_400_sentence(client, sandbox, monkeypatch):
    (sandbox / "strategies").mkdir()
    (sandbox / "strategies" / "bad.yaml").write_text("name: broken\n")
    monkeypatch.setattr(api, "ROOT", sandbox)
    r = client.post("/api/backtests", json={"spec": "strategies/bad.yaml"})
    assert r.status_code == 400
    assert "Could not read strategy strategies/bad.yaml" in r.json()["detail"]
    assert "Traceback" not in r.text


def test_backtest_bad_rule_is_400(client, sandbox, monkeypatch):
    spec = yaml.safe_load((api.ROOT / SPEC).read_text())
    spec["long"]["rules"] = ["close > no_such_indicator"]
    (sandbox / "strategies").mkdir()
    (sandbox / "strategies" / "bad-rule.yaml").write_text(yaml.safe_dump(spec))
    monkeypatch.setattr(api, "ROOT", sandbox)
    r = client.post("/api/backtests", json={"spec": "strategies/bad-rule.yaml", "symbol": "SYNTH:demo"})
    assert r.status_code == 400
    assert "could not run" in r.json()["detail"] and "no_such_indicator" in r.json()["detail"]


def test_backtest_data_failure_is_502(client, sandbox, monkeypatch):
    def fail(*a, **k):
        raise DataError("no data from binance for BTC/USDT 4h")

    monkeypatch.setattr(service, "load_ohlcv", fail)
    r = client.post("/api/backtests", json={"spec": SPEC})
    assert r.status_code == 502
    assert "BINANCE:BTCUSDT" in r.json()["detail"]
    assert not (sandbox / "api").exists()


@pytest.mark.parametrize("body", [
    {"oos": 0}, {"oos": 1}, {"oos": 5}, {"symbol": "CSV:data.csv"}, {"symbol": "nonsense"},
    {"tf": "weekly"}, {"start": "yesterday"}, {"end": "2024/01/01"}])
def test_backtest_rejects_bad_options(client, sandbox, body):
    r = client.post("/api/backtests", json={"spec": SPEC} | body)
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], str)
    assert not (sandbox / "api").exists()


def test_backtest_missing_spec_field_is_422_sentence(client):
    r = client.post("/api/backtests", json={})
    assert r.status_code == 422 and r.json()["detail"] == "Invalid spec: Field required."


@pytest.mark.parametrize("bt_id", [
    "does-not-exist", "a%20b", "x%00y", "..%2F..%2Fetc%2Fpasswd", "..%5C..%5Cx", "%2Fetc%2Fpasswd"])
def test_backtest_bad_ids_are_rejected(client, sandbox, bt_id):
    r = client.get(f"/api/backtests/{bt_id}")
    assert r.status_code in (400, 404)
    assert isinstance(r.json()["detail"], str)


def test_read_result_never_leaves_results_dir(sandbox, monkeypatch):
    (sandbox / "secret.json").write_text('{"x": 1}')
    monkeypatch.setattr(service, "API_RESULTS", sandbox / "api")
    assert service.read_result("../secret") is None
    assert service.read_result("..") is None
    assert service.read_result("a/b") is None


# ── plan ─────────────────────────────────────────────────────
def test_plan_route_matches_contract(client):
    body = {"symbol": "IDX:BBRI", "side": "long", "entry": 4300, "stop": 4200,
            "targets": [4500, 4700], "equity": 100_000_000}
    r = client.post("/api/plan", json=body)
    assert r.status_code == 200
    p = strict(r.text)
    assert set(p) == {"market", "currency", "lot_size", "risk_per_trade_pct", "risk_amount",
                      "stop_distance", "qty", "lots", "position_value", "position_pct", "fees",
                      "loss_at_stop", "targets", "checks", "ok"}
    assert p["market"] == "idx" and p["qty"] % 100 == 0
    assert p["position_pct"] <= client.get("/api/meta").json()["risk"]["position"]["max_position_pct"]
    assert [c["id"] for c in p["checks"]] == ["stop_side", "short_allowed", "min_reward_risk",
                                              "max_position_pct", "size_nonzero", "price_step"]
    assert set(p["targets"][0]) == {"price", "rr", "profit"}


def test_plan_names_an_idx_price_the_exchange_does_not_take(client):
    def step(**x):
        body = {"symbol": "IDX:BBRI", "side": "long", "entry": 4000, "stop": 3800, "targets": [4600], "equity": 100_000_000} | x
        out = client.post("/api/plan", json=body).json()
        return next(c for c in out["checks"] if c["id"] == "price_step"), out["ok"]

    assert step() == ({"id": "price_step", "label": "Every price is one the exchange accepts", "pass": True, "value": 4000, "limit": 10}, True)
    bad, ok = step(stop=3801)
    assert (bad["pass"], bad["value"], bad["limit"], ok) == (False, 3801, 10, False)
    assert step(entry=196, stop=183, targets=[230])[0]["pass"]  # under 200 every rupiah counts, from 200 two


def test_plan_route_reports_failed_checks_with_200(client):
    r = client.post("/api/plan", json={"symbol": "IDX:BBRI", "side": "short", "entry": 4300,
                                       "stop": 4200, "targets": [4000], "equity": 100_000_000})
    p = r.json()
    assert r.status_code == 200 and p["ok"] is False
    failed = {c["id"] for c in p["checks"] if not c["pass"]}
    assert {"stop_side", "short_allowed"} <= failed


@pytest.mark.parametrize("body", [
    {"equity": 0}, {"equity": -1}, {"entry": 0}, {"stop": 4300}, {"side": "sideways"},
    {"targets": [4000]}, {"entry": "abc"}, {"symbol": ""}, {"equity": None}])
def test_plan_invalid_input_is_422_sentence(client, body):
    ok = {"symbol": "IDX:BBRI", "side": "long", "entry": 4300, "stop": 4200, "targets": [4500],
          "equity": 100_000_000}
    r = client.post("/api/plan", json=ok | body)
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], str) and r.json()["detail"].endswith(".")


def test_plan_missing_field_is_422(client):
    r = client.post("/api/plan", json={"symbol": "IDX:BBRI", "side": "long", "entry": 1})
    assert r.status_code == 422 and isinstance(r.json()["detail"], str)


# ── bots ─────────────────────────────────────────────────────
def test_workflows_list_their_steps(client):
    flows = {w["id"]: w for w in client.get("/api/workflows").json()["workflows"]}
    steps = {s["id"]: s for s in flows["new-position"]["steps"]}
    assert steps["context"]["parallel"] is True and steps["context"]["run"] == ["research.technicals", "news", "insider"]
    assert steps["plan"]["run"] == ["trade-planner"] and steps["gate"]["gate"] and steps["gate"]["run"] == []


def test_bots_list_and_run(client, monkeypatch):
    bots = client.get("/api/bots").json()["bots"]
    assert bots and set(bots[0]) == {"id", "name", "role", "model", "steps", "subagents"}
    assert all(set(s) == {"name", "description"} for b in bots for s in b["subagents"])
    assert any(s["parallel"] and len(s["run"]) > 1 for b in bots for s in b["steps"])  # the Screener's evidence step
    bot_id = bots[0]["id"]

    seen = []
    monkeypatch.setattr(api.claude_cli, "run_bot",
                        lambda bot, task, **k: seen.append((bot, task, k)) or {"ok": True, "result": "# done"})
    r = client.post(f"/api/bots/{bot_id}/run", json={"task": "  look at BBRI  "})
    assert r.status_code == 200
    assert r.json()["ok"] is True and r.json()["result"] == "# done"
    assert isinstance(r.json()["duration_s"], float)
    assert seen == [(bot_id, "look at BBRI", {"report": True})]  # Desk runs ask for the report format


def test_perpetuals_run_when_funding_is_charged_and_are_refused_without_it(client, monkeypatch):
    from lemma.backtest import engine
    assert engine.perp_problem("BINANCE:BTCUSDT") is None
    assert engine.perp_problem("BYBIT:BTCUSDT.P") is None  # config/markets.yaml charges crypto funding (D-096)
    no_funding = engine.Costs(0.1, 0.1, 5, 0, 0.0)
    assert "funding" in engine.perp_problem("BYBIT:BTCUSDT.P", no_funding)
    monkeypatch.setattr(api.service, "load_data", lambda *a, **k: pytest.fail("should not fetch bars"))
    monkeypatch.setattr(engine, "perp_problem", lambda s, c=None: "no funding")
    r = client.post("/api/backtests", json={"spec": SPEC, "symbol": "BYBIT:BTCUSDT.P"})
    assert r.status_code == 422


def test_report_format_only_on_desk_runs():
    from lemma.core import claude_cli
    from lemma.core.registry import Registry
    reg = Registry.load()
    bot = next(iter(reg.bots.values()))
    assert "```lemma" not in claude_cli.system_prompt(reg, bot)
    assert "```lemma" in claude_cli.system_prompt(reg, bot, report=True)


def test_bot_run_failures(client, monkeypatch):
    bot_id = client.get("/api/bots").json()["bots"][0]["id"]
    assert client.post("/api/bots/nope/run", json={"task": "x"}).status_code == 404
    assert client.post(f"/api/bots/{bot_id}/run", json={"task": ""}).status_code == 422
    monkeypatch.setattr(api.claude_cli, "run_bot", lambda b, t, **k: {"ok": False, "error": "Claude Code CLI not found."})
    r = client.post(f"/api/bots/{bot_id}/run", json={"task": "x"})
    assert r.status_code == 502 and "not found" in r.json()["detail"]

    def slow(b, t, **k):
        raise subprocess.TimeoutExpired("claude", 1)

    monkeypatch.setattr(api.claude_cli, "run_bot", slow)
    assert client.post(f"/api/bots/{bot_id}/run", json={"task": "x"}).status_code == 504


# ── static UI ────────────────────────────────────────────────
def test_mount_ui_only_when_built(tmp_path):
    dist = tmp_path / "dist"
    other = FastAPI()
    other.get("/api/x")(lambda: {"x": 1})
    api.mount_ui(other, dist)  # no ui/dist yet: nothing mounted, API still works
    assert TestClient(other).get("/").status_code == 404

    dist.mkdir()
    (dist / "index.html").write_text("<h1>terminal</h1>")
    (dist / "app.js").write_text("console.log(1)")
    built = FastAPI()
    built.get("/api/x")(lambda: {"x": 1})
    api.mount_ui(built, dist)
    c = TestClient(built)
    assert "<h1>terminal</h1>" in c.get("/").text
    assert c.get("/app.js").text == "console.log(1)"
    assert c.get("/api/x").json() == {"x": 1}  # API routes still win over the "/" mount
    (dist / "assets").mkdir()
    (dist / "assets" / "index-abc.js").write_text("1")
    assert c.get("/").headers["cache-control"] == "no-cache"  # an old page would name files a later build no longer has
    assert "immutable" in c.get("/assets/index-abc.js").headers["cache-control"]
    assert "immutable" not in c.get("/assets/gone.js").headers.get("cache-control", "")


def test_two_askers_share_one_load(monkeypatch):
    """Leaving a slow Quant tab and coming back used to start the same minute-long job again (2026-12-24)."""
    monkeypatch.setattr(api, "_cache", {})
    calls, gate = [], threading.Event()

    def slow():
        calls.append(1)
        gate.wait(5)
        return len(calls)

    got = []
    askers = [threading.Thread(target=lambda: got.append(api._cached("k", 60, slow))) for _ in range(3)]
    for t in askers:
        t.start()
    time.sleep(0.05)
    gate.set()
    for t in askers:
        t.join(5)
    assert got == [1, 1, 1] and api._loading == {}


def test_who_waited_for_a_failed_load_gets_its_error_and_the_next_asker_tries_again(monkeypatch):
    monkeypatch.setattr(api, "_cache", {})
    calls, gate = [], threading.Event()

    def dead():
        calls.append(1)
        gate.wait(5)
        raise DataError("timed out")

    def ask():
        try:
            api._cached("k", 60, dead)
        except DataError as e:
            got.append(str(e))

    got = []
    askers = [threading.Thread(target=ask) for _ in range(3)]
    for t in askers:
        t.start()
    time.sleep(0.05)
    gate.set()
    for t in askers:
        t.join(5)
    assert got == ["timed out"] * 3 and calls == [1] and api._loading == {}
    assert api._cached("k", 60, lambda: "back") == "back"


def test_a_full_cache_keeps_the_answers_that_last_longest(monkeypatch):
    monkeypatch.setattr(api, "_cache", {})
    api._cached("countries", 86_400, lambda: 1)
    for i in range(300):
        api._cached(("candles", i), 30, lambda: 1)
    assert "countries" in api._cache and ("candles", 299) in api._cache and len(api._cache) <= 256


def test_a_dead_calendar_feed_is_not_asked_again_by_every_poll(client, monkeypatch):
    calls = []

    def dead():
        calls.append(1)
        raise TimeoutError

    monkeypatch.setattr(api.q_calendar, "fetch", dead)
    first, second = client.get("/api/events").json(), client.get("/api/events").json()
    assert first["error"] == second["error"] == "The calendar feed did not answer (TimeoutError)." and calls == [1]


def test_an_analysis_that_waited_too_long_in_the_queue_says_so(client, monkeypatch):
    class Busy:
        def acquire(self, timeout):
            return False

    monkeypatch.setattr(api, "_analysis_lock", Busy())
    monkeypatch.setattr(api, "_stock_hits", {})
    r = client.get("/api/stock/analysis", params={"symbol": "IDX:BBRI"})
    assert r.status_code == 503 and "Try again in a minute" in r.json()["detail"]


# ── unexpected errors ────────────────────────────────────────
def test_unexpected_error_is_json_sentence_not_a_trace(monkeypatch):
    def boom():
        raise RuntimeError("secret internals")

    monkeypatch.setattr(api.Registry, "load", boom)
    r = TestClient(api.app, raise_server_exceptions=False).get("/api/bots")
    assert r.status_code == 500
    assert r.json() == {"detail": "The server hit an unexpected RuntimeError. "
                                  "Check the API log and try again."}
    assert "secret" not in r.text


def test_watchlist_accepts_venue_prefixed_entries():
    wl = {"watchlists": {"idx": ["BBRI"], "crypto": ["BTC/USDT", "BYBIT:ETHUSDT.P"]}}
    assert api._watchlist(wl) == [
        {"symbol": "IDX:BBRI", "market": "idx", "ticker": "BBRI"},
        {"symbol": "BINANCE:BTCUSDT", "market": "crypto", "ticker": "BTCUSDT"},
        {"symbol": "BYBIT:ETHUSDT.P", "market": "crypto", "ticker": "ETHUSDT.P"},
    ]


def test_session_close_takes_the_latest_local_day():
    idx = pd.date_range("2026-11-23 02:00", periods=60, freq="15min", tz="UTC")  # 09:00 Jakarta on 23 Nov, 15 hours
    close = pd.Series(range(60), index=idx, dtype=float)
    # Jakarta (UTC+7): bars from 09:00 to 23:45 on the 23rd are 60 bars, all one local day
    assert api._session_close(close, "Asia/Jakarta") == list(close)
    # the last 4 bars cross local midnight (00:00 on the 24th), so a 4-bar new day falls back to the last 24 bars
    longer = pd.Series(range(64), index=pd.date_range("2026-11-23 02:00", periods=64, freq="15min", tz="UTC"), dtype=float)
    assert api._session_close(longer, "Asia/Jakarta") == list(longer.tail(24))


def test_tv_drawings_serves_one_symbol_from_the_newest_export(client, tmp_path, monkeypatch):
    (tmp_path / "drawings-2026-11-01.json").write_text(json.dumps({"symbols": {"BINANCE:BTCUSDT": {"shapes": [{"id": "old"}]}}}))
    (tmp_path / "drawings-2026-11-24.json").write_text(json.dumps(
        {"pulledAt": "x", "symbols": {"BINANCE:BTCUSDT": {"mintick": 0.01, "shapes": [{"id": "a", "tool": "LineToolHorzLine"}]}}}))
    (tmp_path / "drawings-2026-11-23.json").write_text(json.dumps({"layout": "no per-symbol data"}))  # older export shape: skipped
    monkeypatch.setattr(api, "TV_DIR", tmp_path)
    api._tv_cache.update(key=None, data=None)
    r = client.get("/api/tv-drawings", params={"symbol": "binance:btcusdt"}).json()
    assert r["mintick"] == 0.01 and [s["id"] for s in r["shapes"]] == ["a"]
    assert client.get("/api/tv-drawings", params={"symbol": "IDX:BBRI"}).json()["shapes"] == []
    api._tv_cache.update(key=None, data=None)


def _live(client, key, after=0):
    for _ in range(200):
        r = client.get(f"/api/bots/live/{key}", params={"after": after}).json()
        if r["ended"]:
            return r
        time.sleep(0.01)
    raise AssertionError("the run did not end")


def test_a_bot_run_goes_on_when_the_page_leaves(client, monkeypatch):
    """Reloading the page used to close the run's connection, and that killed the run (2026-12-24)."""
    gate, cc = threading.Event(), api.claude_cli

    def fake(bot_id, task, **kw):
        yield {"type": "start"}
        yield {"type": "step", "kind": "read"}
        gate.wait(5)
        yield {"type": "result", "ok": True, "result": task, "duration_s": 1.0}

    monkeypatch.setattr(cc, "stream_bot", fake)
    monkeypatch.setattr(cc, "LIVE", {})
    assert client.post("/api/bots/nope/start", json={"task": "hi"}).status_code == 404
    key = client.post("/api/bots/research/start", json={"task": "hi"}).json()["key"]
    assert [(r["key"], r["bot"], r["task"]) for r in client.get("/api/bots/live").json()["runs"]] == [(key, "research", "hi")]
    gate.set()
    run = _live(client, key)
    assert [e["type"] for e in run["events"]] == ["start", "step", "result"] and run["events"][0]["t"] > 0
    assert [e["type"] for e in _live(client, key, after=2)["events"]] == ["result"]  # only what is new
    monkeypatch.setattr(api, "IMPROVE_JOBS", {"a1": {"spec": "strategies/x.yaml", "status": "running"}, "b2": {"spec": "y", "status": "done"}})
    assert client.get("/api/bots/live").json() == {"runs": [], "improving": [{"key": "a1", "spec": "strategies/x.yaml"}]}
    assert client.get("/api/bots/live/nope").status_code == 404


def test_a_broken_bot_run_ends_with_an_error_event(client, monkeypatch):
    def fake(bot_id, task, **kw):
        yield {"type": "start"}
        raise RuntimeError("boom")

    monkeypatch.setattr(api.claude_cli, "stream_bot", fake)
    monkeypatch.setattr(api.claude_cli, "LIVE", {})
    last = _live(client, client.post("/api/bots/research/start", json={"task": "hi"}).json()["key"])["events"][-1]
    assert last["type"] == "error" and "boom" in last["message"]


def _fake_batch(monkeypatch, scores):
    """A finished batch with 12 pooled trades; `scores` None = a run saved before scores were kept."""
    rs = [2.0, -1.0, 1.5, -1.0, -1.0, 3.0, -1.0, 1.0, -1.0, 2.0, -1.0, -1.0]
    trades = [{"symbol": "IDX:X", "r": r, **({} if scores is None else {"score": s})} for r, s in zip(rs, scores or rs, strict=True)]
    # the 2x-cost figure covers every trade, so the cost of a trade is all-trade expectancy (0.35) minus it: 0.10R
    job = {"spec": SPEC, "detail": {"stats": {"is": {"trades": 20, "expectancy_r": 0.40},
                                              "oos": {"trades": 20, "expectancy_r": 0.30}, "x2_expectancy_r": 0.25}}}
    monkeypatch.setattr(api.batch_runner, "get_job", lambda _id: job)
    monkeypatch.setattr(api.batch_runner, "get_trades", lambda _id: {"trades": trades, "is_r": [1.0, -1.0]})
    return rs


def test_batch_monte_carlo_filter_and_models(client, monkeypatch):
    rs = _fake_batch(monkeypatch, [0, 1, 2, 3, 3, 4, 2, 5, 1, 3, 0, 3])  # 6 trades have score >= 3
    url = "/api/backtests/batch/abc/monte-carlo?runs=200"
    base = strict(client.get(url).text)
    assert (base["model"], base["seed"], base["min_score"]) == ("bootstrap", montecarlo.SEED, 0)
    assert base["trades_total"] == base["trades_kept"] == base["trades"] == 12 and base["filter_available"] is True
    assert base["final"] == montecarlo.visual(rs, base["risk_pct"], base["dd"]["limit"], runs=200)["final"]  # unchanged
    assert client.get(url + "&model=bootstrap&seed=11").json()["final"] == base["final"]
    strong = strict(client.get(url + "&min_score=3").text)
    assert (strong["trades_total"], strong["trades_kept"], strong["trades"]) == (12, 6, 6)
    sc = strict(client.get(url + "&model=scenario&seed=4").text)
    assert sc["inputs"]["model"] == "scenario" and sc["inputs"]["cost"]["cost_r"] == pytest.approx(0.10)
    assert sc["seed"] == 4 and sc["final"] != client.get(url + "&model=scenario&seed=5").json()["final"]
    allin = strict(client.get(url + "&scope=all&min_score=3").text)  # in-sample R carry no score: left out, and said so
    assert allin["trades_total"] == 12 and "in-sample" in allin["filter_note"]
    few = strict(client.get(url + "&min_score=6").text)  # nothing passes: the usual empty shape, never an error
    assert (few["trades"], few["runs"], few["trades_kept"], few["trades_total"]) == (0, 0, 0, 12)
    assert client.get(url + "&model=x").status_code == 422 and client.get(url + "&seed=-1").status_code == 422


def test_batch_monte_carlo_without_saved_scores(client, monkeypatch):
    _fake_batch(monkeypatch, None)
    r = client.get("/api/backtests/batch/abc/monte-carlo?runs=200&min_score=3&scope=all")
    assert r.status_code == 200
    mc = strict(r.text)
    assert mc["filter_available"] is False and "run the batch again" in mc["filter_note"]
    assert mc["trades_kept"] == mc["trades_total"] == mc["trades"] == 14  # nothing dropped, in-sample included


def test_backtest_monte_carlo_scenario_and_filter(client, sandbox):
    full = client.post("/api/backtests", json={"spec": SPEC, "symbol": "SYNTH:demo"}).json()
    mc = strict(client.get(f"/api/backtests/{BT_ID}/monte-carlo?runs=200&model=scenario&min_score=1").text)
    oos = [t for t in full["trades"] if t["entry_time"] >= full["cut"]]
    assert mc["trades_total"] == len(oos) and mc["trades_kept"] == sum((t["score"] or 0) >= 1 for t in oos)
    assert mc["filter_available"] is True and mc["inputs"]["model"] == "scenario"


def test_source_accepts_chinese_coin_names_but_no_paths():
    """哈基米USDT.P is a live Binance perp; its chart was refused as an unsupported symbol (2026-11-29)."""
    assert api._source("BINANCE:哈基米USDT.P") == api._source("BINANCE:BTCUSDT.P")
    for bad in ("哈基米USDT.P", "CSV:哈基米", "BINANCE:哈基米 USDT", "BINANCE:哈基米\\x", "BINANCE:哈基米\n", "BINANCE:哈基米?a=1&b"):
        with pytest.raises(api.HTTPException):
            api._source(bad)

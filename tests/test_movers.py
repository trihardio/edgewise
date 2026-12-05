"""Movers: Binance HTTP is replaced by a fake, so the tests run offline."""
import json

import pytest
from fastapi.testclient import TestClient

from edgewise.api import app as api
from edgewise.data import movers

INFO = {"symbols": [
    {"symbol": "BLESSUSDT", "baseAsset": "BLESS", "quoteAsset": "USDT", "status": "TRADING"},
    {"symbol": "BTCUSDT", "baseAsset": "BTC", "quoteAsset": "USDT", "status": "TRADING"},
    {"symbol": "EVAAUSDT", "baseAsset": "EVAA", "quoteAsset": "USDT", "status": "TRADING"},
    {"symbol": "USDCUSDT", "baseAsset": "USDC", "quoteAsset": "USDT", "status": "TRADING"},
    {"symbol": "BTCUPUSDT", "baseAsset": "BTCUP", "quoteAsset": "USDT", "status": "TRADING"},
    {"symbol": "ETHBTC", "baseAsset": "ETH", "quoteAsset": "BTC", "status": "TRADING"},
    {"symbol": "OLDUSDT", "baseAsset": "OLD", "quoteAsset": "USDT", "status": "BREAK"},
    {"symbol": "牛来USDT", "baseAsset": "牛来", "quoteAsset": "USDT", "status": "TRADING"},
]}
TICKERS = [
    {"symbol": "BLESSUSDT", "quoteVolume": "5000"}, {"symbol": "BTCUSDT", "quoteVolume": "9000000"},
    {"symbol": "EVAAUSDT", "quoteVolume": "100"}, {"symbol": "USDCUSDT", "quoteVolume": "99999999"},
    {"symbol": "BTCUPUSDT", "quoteVolume": "99999998"}, {"symbol": "ETHBTC", "quoteVolume": "99999997"},
    {"symbol": "OLDUSDT", "quoteVolume": "99999996"}, {"symbol": "牛来USDT", "quoteVolume": "99999995"},
]
ROLLING = {"BLESSUSDT": (36.75, 0.020038), "BTCUSDT": (0.75, 61243.7), "EVAAUSDT": (-19.67, 3.3748)}


@pytest.fixture(autouse=True)
def fake_binance(monkeypatch):
    calls = []

    def get(path, **params):
        calls.append((path, params))
        if path == "exchangeInfo":
            return INFO
        if path == "ticker/24hr":
            return TICKERS
        if path == "ticker":
            syms = json.loads(params["symbols"])
            assert params["windowSize"] == "1h" and params["type"] == "FULL"
            return [{"symbol": s, "priceChangePercent": str(ROLLING[s][0]), "lastPrice": str(ROLLING[s][1])}
                    for s in syms if s in ROLLING]
        raise AssertionError(path)

    monkeypatch.setattr(movers, "_get", get)
    monkeypatch.setattr(movers, "_good", None)
    monkeypatch.setattr(movers, "_symbols", None)
    monkeypatch.setattr(movers, "_good_at", 0.0)
    return calls


def test_sorted_by_absolute_change_and_limited(fake_binance):
    out = movers.get(limit=2)
    assert [m["ticker"] for m in out["movers"]] == ["BLESSUSDT", "EVAAUSDT"]  # |36.75| then |-19.67|
    assert out["movers"][1] == {"symbol": "BINANCE:EVAAUSDT", "ticker": "EVAAUSDT", "change_pct": -19.67, "last": 3.3748}
    assert out["window"] == "1h" and out["stale"] is False and out["as_of"].endswith("Z")


def test_stablecoins_leveraged_and_non_usdt_or_halted_pairs_are_dropped(fake_binance):
    out = movers.get(limit=50)
    assert {m["ticker"] for m in out["movers"]} == {"BLESSUSDT", "BTCUSDT", "EVAAUSDT"}
    asked = [s for c in fake_binance if c[0] == "ticker" for s in json.loads(c[1]["symbols"])]
    assert "牛来USDT" not in asked  # non-ASCII names make Binance reject the whole chunk


def test_rolling_request_is_chunked_and_cached(fake_binance):
    movers.get()
    movers.get()
    paths = [c[0] for c in fake_binance]
    assert paths == ["exchangeInfo", "ticker/24hr", "ticker"]  # second call served from cache
    assert movers.get()["movers"][0]["ticker"] == "BLESSUSDT"


def test_exchange_info_is_cached_for_a_day_and_chunks_are_at_most_100(monkeypatch, fake_binance):
    many = [{"symbol": f"C{i}USDT", "baseAsset": f"C{i}", "quoteAsset": "USDT", "status": "TRADING"}
            for i in range(150)]
    monkeypatch.setattr(movers, "_get", _fake_many(many, fake_binance))
    movers.get()
    movers._good_at = 0.0  # force a refetch of the ticker data only
    movers.get()
    names = [c[0] for c in fake_binance]
    assert names.count("exchangeInfo") == 1
    chunks = [json.loads(c[1]["symbols"]) for c in fake_binance if c[0] == "ticker"]
    assert [len(c) for c in chunks] == [100, 50, 100, 50]  # two fetches of 150 symbols, each in chunks


def _fake_many(info_symbols, calls):
    def get(path, **params):
        calls.append((path, params))
        if path == "exchangeInfo":
            return {"symbols": info_symbols}
        if path == "ticker/24hr":
            return [{"symbol": s["symbol"], "quoteVolume": str(1000 - i)} for i, s in enumerate(info_symbols)]
        return [{"symbol": s, "priceChangePercent": "1", "lastPrice": "2"} for s in json.loads(params["symbols"])]
    return get


def test_provider_error_serves_last_good_as_stale(monkeypatch, fake_binance):
    movers.get()
    movers._good_at = 0.0  # cache expired
    monkeypatch.setattr(movers, "_get", _always_fail)
    out = movers.get(limit=3)
    assert out["stale"] is True and out["movers"][0]["ticker"] == "BLESSUSDT"


def test_provider_error_without_history_raises(monkeypatch, fake_binance):
    monkeypatch.setattr(movers, "_get", _always_fail)
    with pytest.raises(movers.MoversError):
        movers.get()


def _always_fail(path, **params):
    raise ConnectionError("offline")


def test_route_returns_502_without_history(monkeypatch, fake_binance):
    monkeypatch.setattr(movers, "_get", _always_fail)
    res = TestClient(api.app).get("/api/movers?limit=5")
    assert res.status_code == 502 and res.json()["detail"].startswith("Binance market data is unavailable")


def test_route_caps_limit_at_50(fake_binance):
    assert TestClient(api.app).get("/api/movers?limit=51").status_code == 422
    body = TestClient(api.app).get("/api/movers?limit=5").json()
    assert body["movers"][0]["symbol"] == "BINANCE:BLESSUSDT"


def test_a_coin_that_only_ends_like_a_leveraged_token_stays_in_the_movers(monkeypatch):
    import sys
    me = sys.modules[__name__]
    monkeypatch.setattr(me, "INFO", {"symbols": INFO["symbols"] + [
        {"symbol": "JUPUSDT", "baseAsset": "JUP", "quoteAsset": "USDT", "status": "TRADING"}]})
    monkeypatch.setattr(me, "TICKERS", TICKERS + [{"symbol": "JUPUSDT", "quoteVolume": "7000"}])
    monkeypatch.setattr(me, "ROLLING", ROLLING | {"JUPUSDT": (5.0, 0.21)})
    assert {m["ticker"] for m in movers.get(limit=50)["movers"]} == {"BLESSUSDT", "BTCUSDT", "EVAAUSDT", "JUPUSDT"}

from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data import symbols

ITEMS = [
    {"symbol": "BINANCE:BTCUSDT", "ticker": "BTCUSDT", "name": "Bitcoin", "market": "crypto", "base": "BTC"},
    {"symbol": "BINANCE:BTCDOMUSDT", "ticker": "BTCDOMUSDT", "name": "BTCDOM", "market": "crypto", "base": "BTCDOM"},
    {"symbol": "BINANCE:WBTCUSDT", "ticker": "WBTCUSDT", "name": "Wrapped Bitcoin", "market": "crypto", "base": "WBTC"},
    {"symbol": "IDX:BBCA", "ticker": "BBCA", "name": "Bank Central Asia Tbk.", "market": "idx"},
    {"symbol": "IDX:BBRI", "ticker": "BBRI", "name": "Bank Rakyat Indonesia (Persero) Tbk.", "market": "idx"},
    {"symbol": "US:AAPL", "ticker": "AAPL", "name": "Apple Inc.", "market": "us"},
]


def tickers(q, watch=()):
    return [r["ticker"] for r in symbols.search(q, list(watch), items=ITEMS)]


def test_coin_name_finds_its_usdt_pair_first():
    assert tickers("btc")[:2] == ["BTCUSDT", "BTCDOMUSDT"]  # exact coin, then prefix
    assert "WBTCUSDT" in tickers("btc")  # contains, ranked last


def test_name_words_and_watchlist_ties():
    assert tickers("apple") == ["AAPL"]
    assert tickers("bank") == ["BBCA", "BBRI"]
    assert tickers("bb", watch=["IDX:BBRI"]) == ["BBRI", "BBCA"]


def test_prefix_limits_the_market():
    assert tickers("IDX:B") == ["BBCA", "BBRI"]
    assert tickers("") == [] and tickers("zzz") == []


def test_route(monkeypatch):
    monkeypatch.setattr(symbols, "catalog", lambda: ITEMS)
    r = TestClient(api.app).get("/api/symbols", params={"q": "btc", "limit": 1})
    assert r.status_code == 200 and r.json()["results"] == [
        {"symbol": "BINANCE:BTCUSDT", "ticker": "BTCUSDT", "name": "Bitcoin", "market": "crypto"}]
    assert TestClient(api.app).get("/api/symbols", params={"q": ""}).status_code == 422


# ── Bybit and perpetuals (.P) ────────────────────────────────
def _m(id_, base, kind, active=True, quote="USDT"):
    return {"id": id_, "base": base, "quote": quote, "active": active, "spot": kind == "spot",
            "swap": kind == "swap", "linear": kind == "swap", "symbol": f"{base}/{quote}" + (f":{quote}" if kind == "swap" else "")}


MARKETS = [_m("BTCUSDT", "BTC", "spot"), _m("BTCUSDT", "BTC", "swap"), _m("1000PEPEUSDT", "1000PEPE", "swap"),
           _m("OLDUSDT", "OLD", "spot", active=False), _m("BTCUSDC", "BTC", "spot", quote="USDC"),
           {**_m("BTCUSDT-27MAR26", "BTC", "swap"), "swap": False, "future": True}]


def test_crypto_rows_list_spot_and_perpetuals_by_venue_id():
    rows = symbols.crypto_rows("BYBIT", MARKETS, {"BTC": {"name": "Bitcoin"}, "PEPE": {"name": "Pepe"}})
    assert [r["symbol"] for r in rows] == ["BYBIT:1000PEPEUSDT.P", "BYBIT:BTCUSDT", "BYBIT:BTCUSDT.P"]
    pepe = rows[0]
    assert (pepe["name"], pepe["base"]) == ("Pepe perpetual", "PEPE")  # so "pepe" finds it as an exact coin


def test_venue_prefix_and_perp_search():
    items = (symbols.crypto_rows("BINANCE", MARKETS, {"BTC": {"name": "Bitcoin"}})
             + symbols.crypto_rows("BYBIT", MARKETS, {"BTC": {"name": "Bitcoin"}}))
    found = [r["symbol"] for r in symbols.search("btc", [], items=items)]
    assert found[:2] == ["BINANCE:BTCUSDT", "BYBIT:BTCUSDT"]  # spot before .P, Binance before Bybit on a tie
    assert set(found) == {"BINANCE:BTCUSDT", "BYBIT:BTCUSDT", "BINANCE:BTCUSDT.P", "BYBIT:BTCUSDT.P"}
    assert [r["symbol"] for r in symbols.search("BYBIT:btc", [], items=items)] == ["BYBIT:BTCUSDT", "BYBIT:BTCUSDT.P"]
    assert [r["symbol"] for r in symbols.search("btcusdt.p", [], items=items)] == ["BINANCE:BTCUSDT.P", "BYBIT:BTCUSDT.P"]
    assert [r["symbol"] for r in symbols.search("btc.p", [], items=items)] == ["BINANCE:BTCUSDT.P", "BYBIT:BTCUSDT.P"]


def test_ccxt_symbol_resolves_tradingview_tickers():
    from types import SimpleNamespace

    from edgewise.data.market import ccxt_symbol
    Ex = SimpleNamespace(markets_by_id={"BTCUSDT": [MARKETS[0], MARKETS[1]], "1000PEPEUSDT": [MARKETS[2]]})

    assert ccxt_symbol(Ex, "BTCUSDT") == "BTC/USDT"
    assert ccxt_symbol(Ex, "BTCUSDT.P") == "BTC/USDT:USDT"
    assert ccxt_symbol(Ex, "1000PEPEUSDT.P") == "1000PEPE/USDT:USDT"
    assert ccxt_symbol(Ex, "ETHUSDT") == "ETH/USDT"  # not in the list: split off the quote
    assert ccxt_symbol(Ex, "ETHUSDT.P") == "ETH/USDT:USDT"
    assert ccxt_symbol(Ex, "BTC/USDT") == "BTC/USDT"

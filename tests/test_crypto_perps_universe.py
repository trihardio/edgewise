"""All-coins crypto universes for the Tester batches (data/crypto_universe.perps, backtest/batch.py): no network."""
from edgewise.backtest import batch
from edgewise.data import crypto_universe as cu


def test_bybit_keeps_coins_and_drops_stocks_etfs_commodities_fx(monkeypatch):
    inst = {"result": {"nextPageCursor": "", "list": [
        {"symbol": "SOLUSDT", "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": ""},
        {"symbol": "1000TAGUSDT", "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": "innovation"},
        {"symbol": "AAPLUSDT", "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": "stock", "marketRegion": "US"},
        {"symbol": "SOXLUSDT", "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": "ETF", "marketRegion": "US"},
        {"symbol": "XAUUSDT", "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": "commodity"},
        {"symbol": "USDCUSDT", "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": ""},
        {"symbol": "DEADUSDT", "status": "Closed", "quoteCoin": "USDT", "contractType": "LinearPerpetual", "symbolType": ""}]}}
    tick = {"result": {"list": [{"symbol": s, "turnover24h": v} for s, v in
                                [("SOLUSDT", "9e8"), ("1000TAGUSDT", "5e6"), ("AAPLUSDT", "1e8"), ("SOXLUSDT", "1e7"),
                                 ("XAUUSDT", "1e9"), ("USDCUSDT", "1e9"), ("DEADUSDT", "0")]]}}
    monkeypatch.setattr(cu, "_get", lambda url: inst if "instruments" in url else tick)
    rows = cu._perp_rows("bybit")
    assert [r["symbol"] for r in rows] == ["BYBIT:SOLUSDT.P", "BYBIT:1000TAGUSDT.P"]
    assert rows[1]["base"] == "TAG"


def test_batch_accepts_perps_and_tiers_majors_on_any_venue(monkeypatch):
    assert batch.MARKETS["crypto"]["symbol"].fullmatch("BYBIT:1000PEPEUSDT.P")
    assert batch.market_of("BYBIT:SOLUSDT.P") == "crypto"
    assert batch.crypto_tier("BYBIT:BTCUSDT.P") == batch.crypto_tier("BINANCE:ETHUSDT") == "majors"
    assert batch.crypto_tier("BINANCE:SOLUSDT.P") == "alts"
    monkeypatch.setattr(cu, "perps", lambda venue: [{"symbol": f"{venue.upper()}:SOLUSDT.P", "base": "SOL"}])
    rows, label = batch.resolve_universe("bybit_all", None)
    assert rows == [("BYBIT:SOLUSDT.P", "SOL")] and label == "All Bybit perps"


def test_binance_perps_keep_one_letter_coins_and_coins_that_end_like_a_leveraged_token(monkeypatch):
    names = ("BTCUSDT", "JUPUSDT", "SYRUPUSDT", "WUSDT", "1000PEPEUSDT", "牛来USDT", "USDCUSDT")
    info = {"symbols": [{"symbol": s, "quoteAsset": "USDT", "contractType": "PERPETUAL", "status": "TRADING",
                         "underlyingType": "COIN"} for s in names]}
    tick = [{"symbol": s, "quoteVolume": str(9 - i)} for i, s in enumerate(names)]
    monkeypatch.setattr(cu, "_get", lambda url: tick if "ticker" in url else info)
    assert [r["base"] for r in cu._perp_rows("binance")] == ["BTC", "JUP", "SYRUP", "W", "PEPE"]

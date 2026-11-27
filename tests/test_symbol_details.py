"""The symbol details panel's data: stocks from Yahoo, crypto from CoinGecko + the exchange. Network mocked."""

import sys
import types
from datetime import date, timedelta
from typing import ClassVar

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data import symbol_details as sd

RECENT = date.today() - timedelta(days=60)
OLD = date.today() - timedelta(days=4000)


@pytest.fixture(autouse=True)
def fresh():
    sd.clear_cache()
    yield
    sd.clear_cache()


class FakeTicker:
    info: ClassVar[dict] = {"longName": "PT Bumi Resources Tbk", "fullExchangeName": "Jakarta", "quoteType": "EQUITY", "sector": "Energy",
            "industry": "Thermal Coal", "currency": "IDR", "marketCap": 5.2e13, "dividendYield": 0.0, "trailingPE": 15.1,
            "trailingEps": 9.33, "totalRevenue": 1.8e9, "profitMargins": 0.1095, "sharesOutstanding": 3.7e11,
            "fiftyTwoWeekHigh": 484.0, "fiftyTwoWeekLow": 112.0, "website": "https://www.bumiresources.com"}

    def __init__(self, t):
        self.t = t

    def get_earnings_dates(self, limit=12):
        idx = pd.DatetimeIndex([pd.Timestamp(RECENT), pd.Timestamp(OLD), pd.Timestamp(date.today() + timedelta(days=30))])
        return pd.DataFrame({"EPS Estimate": [1.9, 0.5, 2.9], "Reported EPS": [2.1, 0.4, float("nan")]}, index=idx)

    def get_earnings_history(self):
        return None


def test_stock_details_keep_recent_eps_and_the_next_estimate(monkeypatch):
    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=FakeTicker))
    d = sd.build("IDX:BUMI")
    assert d["kind"] == "stock" and d["name"] == "PT Bumi Resources Tbk" and d["exchange"] == "IDX"
    assert d["sector"] == "Energy" and d["stats"]["pe_ttm"] == 15.1 and d["stats"]["net_margin_pct"] == pytest.approx(10.95)
    assert d["stats"]["beta"] is None  # not given: stays None, never a made-up 0
    # the 4000-day-old row is dropped; the unreported future quarter is kept as the next estimate
    assert [(r["actual"], r["estimate"]) for r in d["eps"]] == [(2.1, 1.9), (None, 2.9)]
    assert {"label": "Company website", "url": "https://www.bumiresources.com"} in d["links"]
    assert any("idx.co.id" in link["url"] for link in d["links"])


def test_us_stock_links_to_edgar(monkeypatch):
    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=FakeTicker))
    assert any("sec.gov" in link["url"] and "CIK=AAPL" in link["url"] for link in sd.build("US:AAPL")["links"])


class FakeEx:
    def fetch_ticker(self, sym):
        return {"last": 61_500.0, "quoteVolume": 9e8}

    def fetch_funding_rate(self, sym):
        return {"fundingRate": 0.00002}

    def fetch_open_interest(self, sym):
        return {"openInterestAmount": 1000.0, "openInterestValue": None}


COINS = [{"id": "bitcoin", "symbol": "btc", "name": "Bitcoin", "image": "https://img/btc.png", "current_price": 61_485,
          "market_cap": 1.2e12, "fully_diluted_valuation": 1.3e12, "circulating_supply": 2.0e7},
         {"id": "other-btc", "symbol": "btc", "name": "Other", "image": "x", "current_price": 3, "market_cap": 5}]
LINKS = {"links": {"homepage": ["http://www.bitcoin.org"], "whitepaper": "https://bitcoin.org/bitcoin.pdf",
                   "repos_url": {"github": ["https://github.com/bitcoin/bitcoin"]}, "blockchain_site": ["", "https://mempool.space/"],
                   "twitter_screen_name": "bitcoin", "subreddit_url": "https://www.reddit.com/r/Bitcoin/",
                   "telegram_channel_identifier": "", "official_forum_url": [""]}}


def mock_crypto(monkeypatch, coins=COINS):
    calls = []

    def get_json(url):
        calls.append(url)
        if "coins/markets" in url:
            return coins if "page=1" in url else []
        return LINKS

    monkeypatch.setattr(sd, "_get_json", get_json)
    monkeypatch.setattr(sd, "ccxt_client", lambda venue: FakeEx())
    monkeypatch.setattr(sd, "ccxt_symbol", lambda ex, t: t)
    return calls


def test_crypto_details_combine_coingecko_and_the_exchange(monkeypatch):
    calls = mock_crypto(monkeypatch)
    d = sd.build("BINANCE:BTCUSDT")
    assert d["name"] == "Bitcoin / TetherUS" and d["type_label"] == "Spot • Crypto" and d["logo"] == "https://img/btc.png"
    s = d["stats"]
    assert (s["market_cap"], s["fdv"], s["circulating_supply"]) == (1.2e12, 1.3e12, 2.0e7)
    assert s["volume_24h"] == 9e8 and s["vol_mcap"] == pytest.approx(9e8 / 1.2e12)
    assert s["funding_rate_pct"] == pytest.approx(0.002) and s["open_interest"] == 1000 * 61_500
    assert "liquidations_24h" not in s  # no free public feed: the row is not offered
    labels = [link["label"] for link in d["links"]]
    assert labels == ["Website", "Source code", "Explorer", "Whitepaper", "Twitter / X", "Reddit"]
    sd.build("BINANCE:BTCUSDT")
    assert sum("coins/markets" in c for c in calls) == 2 and sum("coins/bitcoin" in c for c in calls) == 1  # cached


def test_coin_with_a_different_price_is_not_shown_as_this_one(monkeypatch):
    mock_crypto(monkeypatch, coins=[{**COINS[0], "current_price": 9.0}])
    d = sd.build("BINANCE:BTCUSDT")
    assert d["stats"]["market_cap"] is None and d["links"] == [] and d["logo"] is None
    assert d["stats"]["volume_24h"] == 9e8 and any("does not match" in n for n in d["notes"])


def test_coingecko_failure_leaves_blanks_and_is_retried_later(monkeypatch):
    def boom(url):
        raise OSError("429")

    monkeypatch.setattr(sd, "_get_json", boom)
    monkeypatch.setattr(sd, "ccxt_client", lambda venue: FakeEx())
    monkeypatch.setattr(sd, "ccxt_symbol", lambda ex, t: t)
    monkeypatch.setattr("edgewise.data.heatmap._binance_assets", dict)  # no Binance name list either
    d = sd.build("BINANCE:ETHUSDT.P")
    assert d["name"] == "ETH / TetherUS Perpetual" and d["stats"]["market_cap"] is None and d["stats"]["volume_24h"] == 9e8
    assert any("CoinGecko did not answer" in n for n in d["notes"])


def test_route(monkeypatch):
    mock_crypto(monkeypatch)
    c = TestClient(api.app)
    r = c.get("/api/symbol-details", params={"symbol": "BINANCE:BTCUSDT"})
    assert r.status_code == 200 and r.json()["kind"] == "crypto"
    assert c.get("/api/symbol-details", params={"symbol": "../etc/passwd"}).status_code == 422
    assert c.get("/api/symbol-details").status_code == 422
    gold = c.get("/api/symbol-details", params={"symbol": "COMEX:GC1!"}).json()
    assert gold["kind"] == "macro" and gold["stats"] == {} and gold["name"] == "Gold"


def test_split_handles_thousand_contracts_and_quotes():
    assert sd._split("BTCUSDT") == ("BTC", "USDT", 1)
    assert sd._split("1000PEPEUSDT") == ("PEPE", "USDT", 1000)
    assert sd._split("ETHBTC") == ("ETH", "BTC", 1)

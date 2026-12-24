"""Heatmap: universes are real files; the providers are replaced so the tests run offline."""

import json
import time

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from lemma.api import app as api
from lemma.data import heatmap, market


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(heatmap, "META_CACHE", tmp_path / "heatmap")

    def no_tags():
        raise ConnectionError("offline")
    monkeypatch.setattr(heatmap, "fetch_binance_assets", no_tags)  # tests never reach binance.com
    heatmap._responses.clear()
    yield
    for t in heatmap._refreshers.values():
        t.join(timeout=5)
    heatmap._responses.clear()
    heatmap._refreshers.clear()


def fake_meta(calls):
    def fetch(symbols, with_sector):
        calls.append(list(symbols))
        return {s: {"market_cap": 1e9 * (i + 1), "exchange": "NMS" if i % 2 else "NYQ",
                    "sector": "Financial Services" if with_sector else None}
                for i, s in enumerate(symbols) if s not in ("AAPL", "BBRI.JK")}  # two tickers fail
    return fetch


def fake_changes(symbols):
    return {s: (110.0, 100.0) for s in symbols if s != "MSFT"}  # MSFT has no price


def test_universe_files_name_their_source():
    for name, n in (("sp500", 480), ("lq45", 45)):
        rows, header = heatmap.load_universe(name)
        assert len(rows) >= n and len({r["symbol"] for r in rows}) == len(rows)
        assert header["source"].startswith("https://") and len(header["fetched"]) == 10
        assert all(r["symbol"] and r["name"] for r in rows)
    assert all(r["sector"] for r in heatmap.load_universe("sp500")[0])


def test_us_groups_by_sector_and_reports_missing(monkeypatch):
    calls = []
    monkeypatch.setattr(heatmap, "fetch_meta", fake_meta(calls))
    monkeypatch.setattr(heatmap, "fetch_changes", fake_changes)
    r = TestClient(api.app).get("/api/heatmap?market=us")
    assert r.status_code == 200
    d = r.json()
    assert set(d) == {"market", "as_of", "source", "size_by", "currency", "groups", "missing", "note",
                      "refreshing"}
    assert d["refreshing"] is False
    assert (d["market"], d["size_by"], d["currency"]) == ("us", "market_cap", "USD")
    assert d["as_of"].endswith("Z") and "sp500" in d["source"] or "S&P 500" in d["source"]
    names = [g["name"] for g in d["groups"]]
    assert "Information Technology" in names and len(names) == 11  # the GICS sectors
    items = [i for g in d["groups"] for i in g["items"]]
    assert all(set(i) == {"symbol", "ticker", "name", "size", "change_pct", "last"} for i in items)
    assert all(i["symbol"].split(":")[0] in ("NASDAQ", "NYSE") for i in items)
    assert d["missing"] == ["US:AAPL"]  # no market cap → no tile, listed instead
    msft = next(i for i in items if i["ticker"] == "MSFT")
    assert msft["change_pct"] is None and msft["last"] is None  # a tile can lack a price
    assert next(i for i in items if i["ticker"] == "NVDA")["change_pct"] == 10.0
    for g in d["groups"]:  # biggest first inside a sector, biggest sector first
        sizes = [i["size"] for i in g["items"]]
        assert sizes == sorted(sizes, reverse=True)
    totals = [sum(i["size"] for i in g["items"]) for g in d["groups"]]
    assert totals == sorted(totals, reverse=True)
    assert "BRK-B" in calls[0] and "BRK.B" not in calls[0]  # Yahoo's spelling of share classes


def test_idx_uses_yahoo_sector_and_jk_tickers(monkeypatch):
    calls = []
    monkeypatch.setattr(heatmap, "fetch_meta", fake_meta(calls))
    monkeypatch.setattr(heatmap, "fetch_changes", fake_changes)
    d = TestClient(api.app).get("/api/heatmap?market=idx").json()
    assert d["currency"] == "IDR" and all(s.endswith(".JK") for s in calls[0]) and len(calls[0]) == 45
    assert [g["name"] for g in d["groups"]] == ["Financial Services"]
    assert d["missing"] == ["IDX:BBRI"] and "IDX-IC" in d["note"]
    assert all(i["symbol"].startswith("IDX:") for i in d["groups"][0]["items"])


def test_slow_fields_are_cached_on_disk_for_a_day(monkeypatch):
    calls = []
    monkeypatch.setattr(heatmap, "fetch_meta", fake_meta(calls))
    monkeypatch.setattr(heatmap, "fetch_changes", fake_changes)
    heatmap.build("idx")
    heatmap.build("idx")
    assert len(calls[0]) == 45 and calls[1] == ["BBRI.JK"]  # second build only retries the gap
    path = heatmap.META_CACHE / "idx-meta.json"
    saved = json.loads(path.read_text())
    saved["fetched_at"] = time.time() - heatmap.META_TTL - 1
    path.write_text(json.dumps(saved))
    heatmap.build("idx")
    assert len(calls[2]) == 45  # a day later everything is fetched again


def test_fresh_map_is_served_without_touching_the_providers(monkeypatch):
    calls = []
    monkeypatch.setattr(heatmap, "fetch_meta", fake_meta(calls))
    monkeypatch.setattr(heatmap, "fetch_changes", fake_changes)
    c = TestClient(api.app)
    first = c.get("/api/heatmap?market=idx").json()
    assert c.get("/api/heatmap?market=idx").json() == first and len(calls) == 1
    heatmap._responses.clear()  # a restart: the map comes back from disk, still no provider call
    assert c.get("/api/heatmap?market=idx").json() == first and len(calls) == 1


def test_old_map_is_served_at_once_while_a_new_one_is_built(monkeypatch):
    prices = {"last": 110.0}
    monkeypatch.setattr(heatmap, "fetch_meta", fake_meta([]))
    monkeypatch.setattr(heatmap, "fetch_changes", lambda syms: {s: (prices["last"], 100.0) for s in syms})
    first = heatmap.get("idx")
    heatmap._responses["idx"]["built_at"] -= heatmap.RESPONSE_TTL + 1
    prices["last"] = 120.0
    stale = heatmap.get("idx")
    assert stale["refreshing"] is True and stale["as_of"] == first["as_of"]
    assert stale["groups"][0]["items"][0]["change_pct"] == 10.0  # still the old numbers
    heatmap._refreshers["idx"].join(timeout=5)
    fresh = heatmap.get("idx")
    assert fresh["refreshing"] is False and fresh["groups"][0]["items"][0]["change_pct"] == 20.0


def test_failed_refresh_keeps_the_old_map(monkeypatch):
    monkeypatch.setattr(heatmap, "fetch_binance_tickers", lambda: [tick("BTC", 9e9)])
    heatmap.get("crypto")
    heatmap._responses["crypto"]["built_at"] -= heatmap.RESPONSE_TTL + 1

    def boom():
        raise ConnectionError("network down")
    monkeypatch.setattr(heatmap, "fetch_binance_tickers", boom)
    assert heatmap.get("crypto")["refreshing"] is True
    heatmap._refreshers["crypto"].join(timeout=5)
    r = TestClient(api.app).get("/api/heatmap?market=crypto")
    assert r.status_code == 200 and r.json()["groups"][0]["items"][0]["ticker"] == "BTC"


def tick(base, vol, last=10.0, chg=1.234, high=None, low=None, quote="USDT"):
    return {"base": base, "quote": quote, "last": last, "change_pct": chg, "quote_volume": vol,
            "high": high or last * 1.05, "low": low or last * 0.95}


def test_crypto_ranks_by_volume_and_drops_pegs_and_leveraged(monkeypatch):
    tickers = [tick("BTC", 9e9), tick("ETH", 5e9), tick("JUP", 4e8), tick("BTCUP", 3e8),
               tick("USDC", 8e9, last=1.0, high=1.0005, low=0.9995),          # listed stablecoin
               tick("NEWUSD", 7e9, last=1.0, high=1.002, low=0.998),          # unlisted peg, caught by rule
               tick("EUR", 6e8, last=1.08),                                    # euro peg, listed
               tick("DEAD", 0.0), tick("SOL", 2e9, quote="BTC")]              # no volume; wrong quote
    tickers += [tick(f"C{i:03d}", 1e6 - i) for i in range(120)]
    monkeypatch.setattr(heatmap, "fetch_binance_tickers", lambda: tickers)
    d = TestClient(api.app).get("/api/heatmap?market=crypto").json()
    assert (d["size_by"], d["currency"], d["missing"]) == ("volume", "USDT", [])
    assert [g["name"] for g in d["groups"]] == ["Crypto"]
    items = d["groups"][0]["items"]
    assert len(items) == 100
    assert [i["ticker"] for i in items[:3]] == ["BTC", "ETH", "JUP"]  # JUP is not a leveraged token
    kept = {i["ticker"] for i in items}
    assert not kept & {"BTCUP", "USDC", "NEWUSD", "EUR", "DEAD", "SOL"}
    assert items[0] == {"symbol": "BINANCE:BTCUSDT", "ticker": "BTC", "name": "BTC", "size": 9e9,
                        "change_pct": 1.23, "last": 10.0}


def test_provider_failure_is_a_502_sentence(monkeypatch):
    def boom():
        raise ConnectionError("network down")
    monkeypatch.setattr(heatmap, "fetch_binance_tickers", boom)
    r = TestClient(api.app).get("/api/heatmap?market=crypto")
    assert r.status_code == 502 and "Binance" in r.json()["detail"]
    monkeypatch.setattr(heatmap, "fetch_meta", lambda symbols, with_sector: {})
    monkeypatch.setattr(heatmap, "fetch_changes", fake_changes)
    r = TestClient(api.app).get("/api/heatmap?market=us")
    assert r.status_code == 502 and "Yahoo" in r.json()["detail"]


def test_price_failure_still_draws_sizes(monkeypatch):
    def boom(symbols):
        raise ConnectionError("rate limited")
    monkeypatch.setattr(heatmap, "fetch_meta", fake_meta([]))
    monkeypatch.setattr(heatmap, "fetch_changes", boom)
    d = TestClient(api.app).get("/api/heatmap?market=us").json()
    items = [i for g in d["groups"] for i in g["items"]]
    assert items and all(i["change_pct"] is None for i in items) and "no 1-day change" in d["note"]


def test_unknown_market_is_422():
    r = TestClient(api.app).get("/api/heatmap?market=bonds")
    assert r.status_code == 422 and "us, idx, crypto" in r.json()["detail"]


def test_us_share_classes_load_with_yahoo_spelling(monkeypatch):
    seen = []
    monkeypatch.setattr(market, "_yfinance", lambda ticker, *a, **k: seen.append(ticker) or market.synthetic())
    market.load_ohlcv("NYSE:BRK.B", "1d")
    assert seen == ["BRK-B"]


ASSETS = {"BTC": {"name": "Bitcoin", "tags": ["Payments"]}, "ETH": {"name": "Ethereum", "tags": []},
          "NVDAB": {"name": "NVIDIA (bStocks)", "tags": ["bStocks"]},
          "AAPLB": {"name": "Apple (bStocks)", "tags": ["bStocks"]},            # not in the hand list
          "XAUT": {"name": "Tether Gold", "tags": ["tCommodities"]},
          "SILVR": {"name": "Silver token", "tags": ["tCommodities"]},           # not in the hand list
          "NEWSTABLE": {"name": "New Stable", "tags": ["stablecoin"]},
          "ONDO": {"name": "Ondo", "tags": ["RWA", "defi"]}}                      # RWA is still crypto


def mixed_tickers():
    ts = [tick("BTC", 9e9), tick("NVDAB", 8e9), tick("AAPLB", 7e9), tick("XAUT", 6e9), tick("SILVR", 5e9),
          tick("NEWSTABLE", 4e9, last=1.0, high=1.03, low=0.97),  # moves too much for the peg rule
          tick("ETH", 3e9), tick("ONDO", 2e9)]
    return ts + [tick(f"C{i:03d}", 1e6 - i) for i in range(120)]


def test_binance_tags_drop_stocks_commodities_and_stablecoins_then_refill(monkeypatch):
    monkeypatch.setattr(heatmap, "fetch_binance_assets", lambda: ASSETS)
    monkeypatch.setattr(heatmap, "fetch_binance_tickers", mixed_tickers)
    d = heatmap.get("crypto")
    items = d["groups"][0]["items"]
    assert len(items) == 100  # refilled from further down the volume list
    assert [i["ticker"] for i in items[:3]] == ["BTC", "ETH", "ONDO"]
    assert not {i["ticker"] for i in items} & {"NVDAB", "AAPLB", "XAUT", "SILVR", "NEWSTABLE"}
    assert items[0]["name"] == "Bitcoin" and items[3]["name"] == "C000"  # Binance's name, else the ticker
    assert "could not be read" not in d["note"]


def test_without_tags_the_hand_list_still_applies(monkeypatch):
    monkeypatch.setattr(heatmap, "fetch_binance_tickers", mixed_tickers)  # tags fetch fails (fixture)
    d = heatmap.get("crypto")
    kept = {i["ticker"] for i in d["groups"][0]["items"]}
    assert not kept & {"NVDAB", "XAUT"}  # in config/universe/crypto.yaml
    assert {"AAPLB", "SILVR"} <= kept  # only the tags would have caught these, and the note says so
    assert "asset tags could not be read" in d["note"]


def test_tags_are_kept_for_a_day_and_survive_a_failed_refresh(monkeypatch):
    calls = []
    monkeypatch.setattr(heatmap, "fetch_binance_assets", lambda: calls.append(1) or ASSETS)
    assert heatmap._binance_assets() == ASSETS and heatmap._binance_assets() == ASSETS and len(calls) == 1
    path = heatmap.META_CACHE / "crypto-assets.json"
    saved = json.loads(path.read_text())
    saved["fetched_at"] -= heatmap.META_TTL + 1
    path.write_text(json.dumps(saved))

    def down():
        raise ConnectionError("binance.com unreachable")
    monkeypatch.setattr(heatmap, "fetch_binance_assets", down)
    assert heatmap._binance_assets() == ASSETS  # the older copy beats no filter at all


def test_stock_bars_built_from_hours_start_at_the_session_open():
    # IDX opens 09:00 Jakarta (02:00 UTC): TradingView's 2h bars start 09:00, 11:00, 13:00, 15:00, not on the UTC hour
    idx = pd.date_range("2026-11-26 02:00", periods=7, freq="1h", tz="UTC")
    df = pd.DataFrame({"open": range(7), "high": range(1, 8), "low": range(7), "close": range(7), "volume": [1.0] * 7},
                      index=idx, dtype=float)
    out = market._resample_session(df, "2h")
    assert [t.strftime("%H:%M") for t in out.index] == ["02:00", "04:00", "06:00", "08:00"]
    assert out["volume"].tolist() == [2.0, 2.0, 2.0, 1.0] and out["high"].iloc[0] == 2.0 and out["open"].iloc[1] == 2.0


def test_a_long_list_is_downloaded_a_hundred_names_at_a_time(monkeypatch):
    """yf.download starts a thread for every ticker: the S&P 500 at once put 500 in the API."""
    import sys
    from types import SimpleNamespace

    sizes = []

    def download(syms, **_):
        sizes.append(len(syms))
        days = pd.DatetimeIndex(["2026-12-22", "2026-12-23"])[-1 if len(sizes) == 3 else 0:]  # one part with fewer days
        return pd.concat({s: pd.DataFrame({"Close": range(1, len(days) + 1)}, index=days) for s in syms}, axis=1)

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=download))
    got = heatmap.fetch_changes([f"S{i}" for i in range(230)])
    assert sizes == [100, 100, 30] and len(got) == 230
    assert got["S0"] == (2.0, 1.0) and got["S229"] == (1.0, None)

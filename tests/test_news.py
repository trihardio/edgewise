import json
import time

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data import fundamentals, news
from edgewise.data.market import DataError

NOW = int(time.time())
RSS = f"""<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Saham BUMI melonjak &amp; asing masuk</title><link>https://a.example/1</link>
  <pubDate>{time.strftime('%a, %d %b %Y %H:%M:%S +0000', time.gmtime(NOW - 120))}</pubDate>
  <description>&lt;p&gt;Harga &lt;b&gt;naik&lt;/b&gt;&lt;/p&gt;</description></item>
<item><title>IPO, Bumi Atsiri Prima (BUAT) tawarkan saham</title><link>https://a.example/2</link>
  <pubDate>{time.strftime('%a, %d %b %Y %H:%M:%S +0000', time.gmtime(NOW - 60))}</pubDate></item>
<item><title>No link</title></item>
<item><title>From the future</title><link>https://a.example/3</link><pubDate>Mon, 01 Jan 2099 00:00:00 +0000</pubDate></item>
</channel></rss>""".encode()
ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom item</title>
<link rel="alternate" href="https://b.example/1"/><updated>2026-11-23T01:00:00Z</updated></entry></feed>"""
BINANCE = json.dumps({"data": {"catalogs": [{"articles": [
    {"code": "abc", "title": "Binance Will List Foo (FOO)", "releaseDate": NOW * 1000}]}]}}).encode()


def test_parse_rss_atom_and_binance():
    items = news.parse_rss(RSS, "Src")
    assert [i["title"] for i in items] == ["Saham BUMI melonjak & asing masuk", "IPO, Bumi Atsiri Prima (BUAT) tawarkan saham",
                                           "From the future"]  # the item without a link is dropped
    assert items[0]["summary"] == "Harga naik" and items[0]["published"] == NOW - 120
    assert items[2]["published"] is None  # a date far ahead is a feed error, not news from 2099
    atom = news.parse_rss(ATOM, "A")
    assert atom[0]["url"] == "https://b.example/1" and atom[0]["published"] == 1795395600
    b = news.parse_binance(BINANCE, "Binance listings")
    assert b[0]["url"].endswith("/abc") and b[0]["published"] == NOW


def test_ticker_tags_are_case_sensitive_names_are_not():
    terms = dict(news.watch_terms("idx"))
    rx = terms["IDX:BUMI"]
    assert rx.search("Saham BUMI melonjak")
    assert not rx.search("IPO, Bumi Atsiri Prima (BUAT)")  # the word, not the ticker
    crypto = dict(news.watch_terms("crypto"))
    link = next(rx for s, rx in crypto.items() if s.endswith("LINKUSDT.P"))
    assert link.search("LINK breaks out") and not link.search("a link to the report")


def test_feed_merges_dedupes_sorts_and_reports_failures(monkeypatch):
    cfg = {"refresh_seconds": 60, "groups": {"idx": {"name": "IDX stocks", "feeds": [
        {"name": "One", "url": "https://one"}, {"name": "Copy", "url": "https://copy"}, {"name": "Down", "url": "https://down"}]}}}
    monkeypatch.setattr(news, "config", lambda: cfg)
    monkeypatch.setattr(news, "_cache", {})

    def fake_get(url, timeout=10):
        if url == "https://down":
            raise OSError("timed out")
        return RSS

    monkeypatch.setattr(news, "_get", fake_get)
    out = news.feed("idx")
    titles = [i["title"] for i in out["items"]]
    assert titles[:2] == ["IPO, Bumi Atsiri Prima (BUAT) tawarkan saham", "Saham BUMI melonjak & asing masuk"]  # newest first
    assert len(titles) == 3  # "Copy" repeats One's links: deduplicated
    assert out["items"][1]["tags"] == ["IDX:BUMI"] and out["items"][0]["tags"] == []
    assert [s["error"] is not None for s in out["sources"]] == [False, False, True]
    with pytest.raises(ValueError):
        news.feed("forex")


def test_news_route(monkeypatch):
    monkeypatch.setattr(news, "feed", lambda g, limit: {"group": g, "items": [], "sources": []})
    c = TestClient(api.app)
    assert c.get("/api/news/crypto").json()["group"] == "crypto"
    assert c.get("/api/news/forex").status_code == 404


def test_fundamentals_rows_and_symbols():
    cols = pd.to_datetime(["2026-09-30", "2026-06-30", "2026-03-31", "2025-12-31", "2025-09-30"])
    df = pd.DataFrame([[120.0, 110, 100, 90, 100], [12, 11, None, 9, 10]], index=["Total Revenue", "Net Income"], columns=cols)
    rows = fundamentals._rows(df, ["Total Revenue", "Net Income", "Gross Profit"], periods=2, yoy_lag=4)
    assert rows[0]["period"] == "2026-09-30" and rows[0]["Total Revenue"] == 120.0
    assert rows[0]["Total Revenue yoy %"] == 20.0 and rows[0]["Net Income yoy %"] == 20.0
    assert "Total Revenue yoy %" not in rows[1]  # no quarter a year before it
    assert "Gross Profit" not in rows[0]  # a line the company doesn't report is left out, not zero
    assert fundamentals.yahoo_ticker("IDX:BBRI") == "BBRI.JK"
    assert fundamentals.yahoo_ticker("NYSE:BRK.B") == "BRK-B"
    with pytest.raises(DataError):
        fundamentals.yahoo_ticker("BYBIT:BTCUSDT.P")

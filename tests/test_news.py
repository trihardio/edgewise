import json
import re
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


RULES = {"Hack": {"important": True, "match": r"\bhack(ed|s)?\b"}, "Dividend": {"match": "dividend"}}


def test_label_marks_important_only_for_important_categories():
    items = [{"title": "Exchange hacked, $10M stolen"}, {"title": "Firm raises dividend"}, {"title": "Quiet day"},
             {"title": "Hack hits dividend payer"}]
    news.label(items, RULES)
    assert [(i["labels"], i["important"]) for i in items] == [(["Hack"], True), (["Dividend"], False), ([], False),
                                                              (["Hack", "Dividend"], True)]  # config order; one important label is enough
    news.label(items, None)  # no rules configured: nothing is labelled
    assert all(i["labels"] == [] and not i["important"] for i in items)


def test_shipped_rules_catch_the_common_cases_and_skip_known_false_hits():
    rules = news.config()["importance"]
    must = {"Q3 earnings beat estimates": "Earnings", "Binance Will List Foo (FOO)": "Listing", "Exchange hacked for $20 million": "Hack",
            "CrowdStrike to buy Zscaler in $44 billion deal as AI supercharges cyberattacks": "Deal",
            "SpaceX sued by Oregon": "Legal", "Jensen Huang reinstated as Nvidia CEO": "Leadership",
            "Tower Bersama Akuisisi 100% Saham EDOTCO": "Deal", "SMGR Kena Sanksi OJK": "Legal"}
    for title, want in must.items():
        it = [{"title": title}]
        news.label(it, rules)
        assert want in it[0]["labels"] and it[0]["important"], title
    for title in ["Bitcoin rebounds as crypto liquidations hit $500M", "Nvidia surge burns short sellers",
                  "OJK respons soal pembicaraan dengan CEO MSCI", "CEO of the year award goes to a baker",
                  "Cyberattacks rise, say analysts"]:
        it = [{"title": title}]
        news.label(it, rules)
        assert not it[0]["important"], title  # a cyberattack headline is not a hack of the company it names


def test_feed_and_search_items_carry_labels(monkeypatch):
    cfg = {"refresh_seconds": 60, "importance": {"Deal": {"important": True, "match": "IPO"}},
           "groups": {"idx": {"name": "IDX stocks", "feeds": [{"name": "One", "url": "https://one"}]}}, "search": {}}
    monkeypatch.setattr(news, "config", lambda: cfg)
    monkeypatch.setattr(news, "_cache", {})
    monkeypatch.setattr(news, "_get", lambda url, timeout=10: RSS)
    ipo = next(i for i in news.feed("idx")["items"] if "IPO" in i["title"])
    assert ipo["labels"] == ["Deal"] and ipo["important"] is True
    hits = news.search("IDX:BUMI")
    assert hits and all("labels" in i and "important" in i for i in hits)


def test_news_search_route(monkeypatch):
    seen = {}

    def fake(symbol, hours, limit):
        seen.update(symbol=symbol, hours=hours, limit=limit)
        return {"items": [{"title": "x"}], "sources": [{"name": "Google News", "count": 1, "error": None}]}

    monkeypatch.setattr(news, "search_report", fake)
    c = TestClient(api.app)
    r = c.get("/api/news/search", params={"symbol": " idx:bbri ", "hours": 24})  # "search" must not be read as a group
    assert r.status_code == 200
    body = r.json()
    assert {k: v for k, v in body.items() if k not in ("digest", "sources")} == {"symbol": "idx:bbri", "group": "idx", "hours": 24, "items": [{"title": "x"}]}
    assert body["sources"][0]["name"] == "Google News"
    assert body["digest"]["total"] == 1 and body["digest"]["lines"]
    assert seen == {"symbol": "idx:bbri", "hours": 24, "limit": 30}
    assert c.get("/api/news/search").status_code == 422  # a symbol is required
    assert c.get("/api/news/search", params={"symbol": "BTC", "hours": 9999}).status_code == 422


MACRO = f"""<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Gold hits record as Fed cut bets grow</title><link>https://m.example/1</link>
  <pubDate>{time.strftime('%a, %d %b %Y %H:%M:%S +0000', time.gmtime(NOW - 60))}</pubDate></item>
<item><title>Brent and WTI slip on OPEC supply worries</title><link>https://m.example/2</link>
  <pubDate>{time.strftime('%a, %d %b %Y %H:%M:%S +0000', time.gmtime(NOW - 120))}</pubDate></item>
<item><title>EUR/USD steadies before ECB; rupiah weakens</title><link>https://m.example/3</link>
  <pubDate>{time.strftime('%a, %d %b %Y %H:%M:%S +0000', time.gmtime(NOW - 180))}</pubDate></item>
</channel></rss>""".encode()


def test_macro_group_tags_and_symbol_routing():
    items = news.parse_rss(MACRO, "FXStreet")
    news._tag(items, news.watch_terms("macro"))
    tags = {i["title"][:4]: i["tags"] for i in items}
    assert tags["Gold"] == ["COMEX:GC1!", "TVC:DXY"]  # "Fed" tags the dollar index
    assert tags["Bren"] == ["NYMEX:CL1!", "NYMEX:BZ1!"]
    assert tags["EUR/"] == ["FX:EURUSD", "FX:USDIDR"]
    assert "macro" in news.GROUPS
    assert [news.group_of(s) for s in ("FX:EURUSD", "COMEX:GC1!", "TVC:DXY", "BINANCE:BTCUSDT")] == ["macro"] * 3 + ["crypto"]


def test_macro_search_query(monkeypatch):
    urls = []
    monkeypatch.setattr(news, "_cache", {})
    monkeypatch.setattr(news, "_pull", lambda f: (urls.append(f["url"]) or [], None))
    monkeypatch.setattr(news, "feed", lambda group, limit=60: {"items": []})
    news.search("COMEX:GC1!")
    news.search("FX:EURUSD")
    google = [u for u in urls if "news.google.com" in u]
    assert "q=%22gold+price%22" in google[0] and "q=%22EUR%2FUSD%22" in google[1]
    assert any("bing.com/news" in u and "gold+price" in u for u in urls)  # the second source asks the same thing


def test_digest_groups_one_story_ranks_important_and_leaves_out_other_companies():
    from edgewise.data import news as nw
    t = 1_795_500_000
    mk = lambda i, title, imp=False, about=True, labels=(): {"id": str(i), "title": title, "published": t - i * 3600,
                                                               "important": imp, "about": about, "labels": list(labels)}
    items = [mk(1, "Saham BUMI Menguat ke Level 129 Setelah Dua Hari Menghijau"),
             mk(2, "BUMI Akuisisi Tambang Tembaga Australia Senilai US$22 Juta", True, labels=["Deal"]),
             mk(3, "Saham BUMI Akuisisi Tambang Tembaga Australia US$22 Juta", True, labels=["Deal"]),
             mk(4, "Bumi Atsiri Tawarkan 534 Juta Saham Lewat IPO", True, about=False, labels=["Deal"])]
    g = nw.digest(items, 90)
    assert g["total"] == 4 and g["about"] == 3 and g["important"] == 2
    assert g["stories"][0]["count"] == 2 and g["stories"][0]["important"]  # two outlets, one story, ranked first
    assert all("Atsiri" not in s["title"] for s in g["stories"])
    assert any("another company" in line for line in g["lines"])


def test_core_name_drops_legal_suffixes(monkeypatch):
    from edgewise.data import news as nw
    from edgewise.data import symbols
    monkeypatch.setattr(symbols, "catalog", lambda: [{"symbol": "IDX:BUMI", "name": "Bumi Resources Tbk."},
                                                     {"symbol": "IDX:BBRI", "name": "PT Bank Rakyat Indonesia (Persero) Tbk"}])
    assert nw._core_name("IDX:BUMI") == "Bumi Resources"
    assert nw._core_name("IDX:BBRI") == "Bank Rakyat"
    assert nw._core_name("IDX:XXXX") is None


def test_ai_summary_feeds_titles_once_and_caches(tmp_path, monkeypatch):
    from edgewise.core import claude_cli
    from edgewise.data import news as nw
    monkeypatch.setattr(nw, "ROOT", tmp_path)
    items = [{"id": "1", "title": "Saham BUMI Akuisisi Tambang", "published": 1_795_500_000, "important": True,
              "labels": ["Deal"], "source": "kontan", "about": True},
             {"id": "2", "title": "Bumi Atsiri IPO", "published": 1_795_500_000, "important": True, "labels": [],
              "source": "x", "about": False}]
    monkeypatch.setattr(nw, "search", lambda s, h, n: items)
    calls = []
    monkeypatch.setattr(claude_cli, "ask", lambda p, sysmsg: calls.append(p) or {"text": "In short: deal.", "cost_usd": 0.002})
    a = nw.ai_summary("IDX:BUMI", 2160)
    b = nw.ai_summary("IDX:BUMI", 2160)
    assert a["text"] == "In short: deal." and not a["cached"] and b["cached"] and len(calls) == 1
    assert "Akuisisi" in calls[0] and "Atsiri" not in calls[0]  # other companies never reach the model
    assert nw.ai_summary("IDX:BUMI", 2160, refresh=True)["cached"] is False and len(calls) == 2
    for coin in ("牛来", "龙虾"):  # two Chinese names of the same length must not share a cache file
        nw.ai_summary(f"BINANCE:{coin}USDT.P", 2160)
    assert len(list((tmp_path / "data" / "cache" / "news_ai").glob("BINANCE_*"))) == 2


def test_ai_summary_route_is_post_only_and_blocks_foreign_pages(monkeypatch):
    monkeypatch.setattr(news, "ai_summary", lambda s, h, r: {"text": "ok", "symbol": s, "hours": h})
    c = TestClient(api.app)
    assert c.post("/api/news/summary", json={"symbol": "IDX:BUMI", "hours": 720}).json()["hours"] == 720
    assert c.post("/api/news/summary", json={"symbol": "IDX:BUMI"}, headers={"Origin": "https://evil.example"}).status_code == 403
    assert c.post("/api/news/summary", json={"symbol": "IDX:BUMI", "hours": 9999}).status_code == 422


def test_search_never_caches_a_total_failure(monkeypatch):
    """Every source failing must raise (the route says so) rather than be cached and shown as "no news"."""
    monkeypatch.setattr(news, "_cache", {})
    monkeypatch.setattr(news, "_pull", lambda f: ([], "HTTPError: HTTP Error 429: Too Many Requests"))
    monkeypatch.setattr(news, "feed", lambda group, limit=60: {"items": []})
    monkeypatch.setattr(news, "_core_name", lambda s: "Apple")
    import pytest as _pt
    with _pt.raises(RuntimeError, match="429"):
        news.search_report("US:AAPL", 72, 10)
    assert news._cache == {}


def test_pull_retries_a_network_blip_once_but_not_a_refusal(monkeypatch):
    import urllib.error
    calls = []

    def flaky(url, timeout=10):
        calls.append(url)
        if len(calls) == 1:
            raise urllib.error.URLError("[Errno 8] nodename nor servname provided")
        return b"<rss><channel><item><title>Apple rises</title><link>https://x.example/a</link></item></channel></rss>"
    monkeypatch.setattr(news, "_get", flaky)
    monkeypatch.setattr(news.time, "sleep", lambda s: None)
    got, err = news._pull({"name": "G", "url": "u"})
    assert err is None and len(got) == 1 and len(calls) == 2
    calls.clear()
    monkeypatch.setattr(news, "_get", lambda url, timeout=10: calls.append(url) or (_ for _ in ()).throw(
        urllib.error.HTTPError(url, 429, "Too Many Requests", {}, None)))
    got, err = news._pull({"name": "G", "url": "u"})
    assert got == [] and "429" in err and len(calls) == 1


# ── breaking news ────────────────────────────────────────────
def _breaking_cfg():
    return {"refresh_seconds": 60, "importance": {"Hack": {"match": r"\bhack(ed)?\b"}},
            "breaking": {"hours": 12, "min_outlets": 2, "official": ["Binance listings"], "trusted": ["CoinDesk"], "use": ["Hack"],
                         "rules": {"Exit": r"\bpulls? out\b", "Move": r"\b(plunge|drop)\w*\b.{0,45}\b([1-9]\d|\d{3,})%"},
                         "reject": r"reportedly|\?\s*$|\bcould\b", "veto": r"\bden(y|ies|ied)\b|\bhoax\b"}}


def _breaking_run(monkeypatch, by_group, ok=True):
    def it(title, source, age_min=30, url=None):
        return {"id": f"{source}{title}"[:40], "title": title, "source": source, "published": NOW - age_min * 60,
                "url": url or f"https://x.example/{abs(hash((title, source)))}", "tags": [], "labels": [], "important": False}
    monkeypatch.setattr(news, "config", _breaking_cfg)
    monkeypatch.setattr(news, "_cache", {})
    src = [{"name": "s", "count": 1, "error": None if ok else "down"}]
    monkeypatch.setattr(news, "feed", lambda g, limit=60: {"group": g, "sources": src,
                                                           "items": [it(*a) if isinstance(a, tuple) else a(it) for a in by_group.get(g, [])]})
    return news.breaking()


def test_breaking_needs_a_verified_source_and_drops_rumour(monkeypatch):
    out = _breaking_run(monkeypatch, {
        "crypto": [("Covenant AI pulls out of Bittensor", "CoinDesk"),                 # trusted outlet alone: shown
                   ("Foo exchange hacked, users drained", "Decrypt"),                  # one untrusted outlet: dropped...
                   ("Binance Will List Bar", "Binance listings"),                      # no rule matches: dropped
                   ("Baz pulls out of the deal reportedly", "CoinDesk"),               # hedged wording: ignored
                   ("Qux plunges 25% in an hour", "Cointelegraph")],
        "us": [("Foo exchange hacked, users drained", "CNBCx"),                        # ...until a second outlet runs it
               ("Qux plunges 25% in an hour", "Cointelegraph"),                        # same outlet twice is still one outlet
               ("Acme hack hoax: Acme denies it was hacked", "Nasdaq"),
               ("Acme hacked, funds gone", "CoinDesk")],
        "idx": [("Old hack story hacked", "CoinDesk", 13 * 60),                        # past the 12 h window
                ("Bad link pulls out", "CoinDesk", 5, "javascript:alert(1)")]})
    got = {i["title"]: i for i in out["items"]}
    assert set(got) == {"Covenant AI pulls out of Bittensor", "Foo exchange hacked, users drained"}
    assert got["Covenant AI pulls out of Bittensor"]["basis"] == "trusted" and got["Covenant AI pulls out of Bittensor"]["labels"] == ["Exit"]
    foo = got["Foo exchange hacked, users drained"]
    assert foo["basis"] == "corroborated" and foo["outlets"] == ["CNBCx", "Decrypt"] and foo["markets"] == ["us", "crypto"]
    assert out["items"][0]["published"] >= out["items"][1]["published"]


def test_breaking_official_source_and_failure(monkeypatch):
    out = _breaking_run(monkeypatch, {"crypto": [("Binance pulls out of Zed", "Binance listings")]})
    assert out["items"][0]["basis"] == "official"
    with pytest.raises(RuntimeError, match="every news source failed"):
        _breaking_run(monkeypatch, {}, ok=False)


def test_breaking_route(monkeypatch):
    c = TestClient(api.app)
    monkeypatch.setattr(news, "breaking", lambda: {"fetched_at": 1, "hours": 12, "items": [], "sources": []})
    assert c.get("/api/news/breaking").json()["items"] == []
    def boom():
        raise RuntimeError("every news source failed")
    monkeypatch.setattr(news, "breaking", boom)
    assert c.get("/api/news/breaking").status_code == 502


def test_breaking_rules_in_the_real_config_hit_and_miss():
    b = news.config()["breaking"]
    rx = [re.compile(r, re.IGNORECASE) for r in [news.config()["importance"][n]["match"] for n in b["use"]] + list(b["rules"].values())]
    hit = lambda t: any(r.search(t) for r in rx)
    for t in ["Covenant AI pulls out of Bittensor", "SoftBank drops 15% as AI sell-off ripples", "Fed cuts rates by 50 bps",
              "Binance Will List Foo", "SEC sues Acme over token sale", "Exchange hacked, $200M drained"]:
        assert hit(t), t
    for t in ["Kospi Anjlok 4,49%", "Nvidia falls 5.9% as Nasdaq slips 1.48%", "Harga Emas Antam Turun, Buyback Anjlok Rp 59.000",
              "PCE preview: inflation seen near 3.8% in the Fed's last read before a December hike",
              "FBI's Patel dodges questions about the case"]:
        assert not hit(t), t
    assert re.search(b["reject"], "Binance reportedly hacked", re.IGNORECASE) and re.search(b["veto"], "Binance denies hack", re.IGNORECASE)

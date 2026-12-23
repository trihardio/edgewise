"""The pop-up with a ding: which releases and insider moves are big enough. No network."""

from lemma import events, top_alerts

CFG = events.load_config()  # the real list: a typo in config/events.yaml must fail here
NOW = 1_800_000_000
LIMITS = {"pop_up": {"exchange_usd": 50e6, "trader_usd": 20e6, "fresh_minutes": 10}}


def ev(title, minutes, source="Forex Factory"):
    return {"title": title, "start": NOW + int(minutes * 60), "source": source}


def test_only_top_releases_inside_the_lead_time():
    rows = [ev("USD CPI m/m", 10), ev("USD Core CPI m/m", 10), ev("USD Final GDP q/q", 5), ev("GBP CPI y/y", 5),
            ev("USD PPI m/m", 11), ev("USD CPI y/y", 0), ev("My own reminder", 3, "config/events.yaml")]
    out = top_alerts.releases(rows, CFG, NOW)
    assert [(o["title"], o["start"] - NOW) for o in out] == [("My own reminder", 180), ("CPI", 600)]
    assert out[1]["note"]


def test_every_top_event_matches_the_title_the_feed_or_the_fomc_block_uses():
    titles = ["USD Core CPI m/m", "USD Core PPI m/m", "USD Core PCE Price Index m/m", "USD Non-Farm Employment Change", "FOMC rate decision",
              "FOMC press conference", "USD Fed Chair Powell Speaks", "JPY BOJ Policy Rate"]
    got = [top_alerts.releases([ev(t, 5)], CFG, NOW)[0]["title"] for t in titles]
    assert got == [r["label"] for r in CFG["top"]["events"]]


def move(usd, flow, seen=0, asset="ETH", **kw):
    return {"id": f"{usd}{flow}", "usd": usd, "flow": flow, "seen": NOW - seen, "asset": asset, "risk": None,
            "from": {"owner": "Bybit"}, "to": {"owner": "Binance"}, **kw}


def test_only_very_large_fresh_insider_moves():
    moves = [move(85e6, "to exchange"), move(49e6, "to exchange"), move(300e6, None), move(90e6, "from exchange", seen=700),
             move(None, "to exchange"), move(60e6, "from exchange", asset="USDC"), move(300e6, "internal")]
    trades = [{"asset": "BTC", "kind": "flipped", "side": "short", "usd": 25e6, "rank": 5, "addr": "0x1", "seen": NOW - 60},
              {"asset": "ETH", "kind": "added", "side": "short", "usd": 19e6, "rank": 23, "addr": "0x2", "seen": NOW}]
    out = top_alerts.insider(moves, trades, LIMITS, NOW)
    assert [o["title"] for o in out] == ["$85M of ETH sent to Binance", "$60M of USDC left Bybit", "Top trader #5 flipped to a $25M BTC short"]
    assert len({o["id"] for o in out}) == 3

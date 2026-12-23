"""Weekend Snapback on paper (forwardtest/weekend_snapback.py) against the reviewer's rebuild in round20/review_statarb."""
import json

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import weekend_snapback as ws

HOUR = 3_600
FIX = np.load(bot.ROOT / "tests/fixtures/round20/weekend_snapback.npz")
META = json.loads(str(FIX["meta"]))


class Feed:
    """Binance at `at` hours after Saturday 00:00 UTC. The bid and the ask stand `gap` around the hour's open."""

    def __init__(self, m, arr):
        self.m, self.arr, self.col = m, arr, {s: i for i, s in enumerate(m["syms"])}
        self.at, self.gap, self.calls, self.down = 0, 0.0, 0, False

    def price(self, s, kind="open", h=None):
        return float(self.arr[kind][min(self.at if h is None else h, 62), self.col[s]])

    def get(self, path, **p):
        self.calls += 1
        if self.down:
            raise OSError("no connection")
        m, start = self.m, self.m["start"]
        if path == "exchangeInfo":
            return {"symbols": [{"symbol": s, "contractType": "TRADIFI_PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"} for s in m["syms"]]
                    + [{"symbol": "BTCUSDT", "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"}]}
        if path == "ticker/bookTicker":
            q = {s: self.price(s) for s in m["syms"]}
            return [{"symbol": s, "bidPrice": str(x * (1 - self.gap)), "askPrice": str(x * (1 + self.gap)), "bidQty": "10", "askQty": "20"}
                    for s, x in q.items() if x > 0]
        i = self.col[p["symbol"]]
        if path == "fundingRate":
            return [{"fundingTime": (start + h) * HOUR * 1000 + 2, "fundingRate": str(self.arr["fund"][h, i])} for h in range(min(self.at, 62) + 1)
                    if self.arr["fund"][h, i] and (start + h) * HOUR * 1000 >= p["startTime"]]
        assert path == "klines" and p["interval"] == "1h"
        out, h0 = [], p["startTime"] // (HOUR * 1000) - start
        for h in range(h0, min(h0 + p["limit"], self.at + 1)):
            if h < 0:                                            # the fixture keeps the four days before as a count and a total
                row = [1, 1, 1, 1, 0, 0, m["traded"][i] / m["bars"][i]] if h >= -m["bars"][i] else None
            else:
                o = self.price(p["symbol"], "open", h)
                row = [o, o, o, self.price(p["symbol"], "close", h), 0, 0, 1.0] if o > 0 else None
            if row:
                out.append([(start + h) * HOUR * 1000, *row])
        return out

    def look(self, h, late=20):
        self.at = h
        ws.tick((self.m["start"] + h) * HOUR + late)
        return bot._read(ws.FILE, {})


def account(monkeypatch, folder, m, arr):
    f = Feed(m, arr)
    monkeypatch.setattr(bot, "DIR", folder)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(ws.cn, "get", f.get)
    return f


@pytest.fixture
def feed(tmp_path, monkeypatch):
    m = META[0]
    return account(monkeypatch, tmp_path, m, {k: FIX[f"{m['key']}|{k}"] for k in ("open", "close", "fund")})


def test_the_reviewers_weekend_comes_out_again(feed):
    """Every version takes the same names on the same side in the same hour, and the average of 30 earns the same after costs."""
    entries = []
    for h in range(63):
        L = feed.look(h)
        assert L["error"] is None, L["error"]
        entries += [(i, p["sym"], h, p["side"]) for p in L["lots"] if p["opened"] // HOUR == feed.m["start"] + h for i in p["versions"]]
    assert sorted(entries) == sorted(tuple(e) for e in feed.m["entries"]) and len(entries) > 20
    assert L["lots"] == [] and L["skipped"] == 0
    assert L["equity"] / 100_000 - 1 == pytest.approx(feed.m["ret"], abs=2e-6)
    assert sum(t["pnl"] for t in L["trades"]) == pytest.approx(L["equity"] - 100_000, abs=0.01)
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.1)
    s = ws.status()
    assert s["tier"] == "MOONSHOT" and s["state"] == "running" and s["closed"] == len(L["trades"]) and s["positions"] == []


def test_the_spread_is_kept_at_each_entry_and_exit_and_a_wide_one_is_charged(feed):
    feed.gap = 0.005                                             # half a percent each side: more than the 0.15% of the review
    for h in (3, 47, 57, 62):
        L = feed.look(h)
    t = L["trades"][0]
    assert t["quote"]["spread_pct"] == pytest.approx(1.0) and t["quote"]["ask_usd"] == pytest.approx(2 * t["quote"]["bid_usd"], rel=0.05)
    assert [e["quote"]["spread_pct"] for e in t["exits"]] == [pytest.approx(1.0)] * 3 and [e["parts"] for e in t["exits"]] == [1, 1, 1]
    turned = t["size"] * (1 + sum(e["price"] for e in t["exits"]) / 3 / t["entry"])
    assert t["cost"] == pytest.approx(turned * 0.0055)
    s = ws.status()["spreads"]
    assert s["entries"] == len(L["trades"]) and s["exits"] == 3 * s["entries"] and s["entry_median_pct"] == pytest.approx(1.0)


def test_no_name_gets_more_than_a_tenth_and_the_book_never_passes_1x(feed):
    for h in range(3, 44):
        L = feed.look(h)
    size = {}
    for p in L["lots"]:
        size[p["sym"]] = size.get(p["sym"], 0) + p["size"]
    base = L["weekend"]["base"]
    assert max(size.values()) <= base / 10 + 1e-6 and sum(size.values()) <= base + 1e-6
    assert all(len(h) == len(set(h)) <= 10 for h in L["weekend"]["held"])


def test_nothing_is_read_during_the_week_and_a_late_mac_sells_late(feed):
    assert feed.look(-30)["since"] and feed.calls == 0
    feed.look(3)
    calls = feed.calls
    feed.look(3, late=2_000)
    assert feed.calls == calls                                   # one look an hour
    L = feed.look(10)
    assert L["skipped"] == 6 and L["lots"]
    L = feed.look(60)                                            # slept from Saturday 10:00 to Monday 12:00
    assert all(p["left"] == [feed.m["start"] + 62] for p in L["lots"])
    assert L["lots"][0]["exits"][0]["late_min"] == pytest.approx(13 * 60 + 1 / 3, abs=0.1)


def test_a_failed_read_changes_nothing_and_is_tried_again(feed):
    feed.look(2)
    feed.down = True
    L = feed.look(3)
    assert L["error"] and L["lots"] == [] and L["weekend"] == {"start": 0}
    feed.down = False
    L = feed.look(3, late=200)
    assert L["error"] is None and L["weekend"]["start"] == feed.m["start"]


def test_the_stop_rule_sells_and_stops(feed):
    L = feed.look(3)
    assert L["lots"]
    bot._write(ws.FILE, L | {"peak": 150_000.0})
    L = feed.look(4)
    assert L["killed"] and L["lots"] == [] and L["positions"] == {} and feed.look(5) == L


def test_the_weekend_begins_on_saturday():
    sat = 1_797_638_400 // HOUR                                  # Saturday 19 December 2026, 00:00 UTC
    assert ws.saturday(sat) == ws.saturday(sat + 167) == sat and ws.saturday(sat - 1) == sat - 168

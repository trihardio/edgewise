"""Weekend Snapback, late entry (forwardtest/weekend_snapback_late.py) against the reviewer's rebuild in round22/review_wildcard, on the
break of 18 to 21 December 2026."""
import json

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import weekend_snapback as ws
from lemma.forwardtest import weekend_snapback_late as late

HOUR = 3_600
FIX = dict(np.load(bot.ROOT / "tests/fixtures/round22/weekend_snapback_late.npz"))
META = json.loads(str(FIX["meta"]))
REF, DAY = META["ref"], META["day"]  # hours since 1970: Friday 21:00 and Monday 00:00 UTC


class Feed:
    """Binance at the hour `at`. The names of the fixture, their 21:00 prices of 60 days, and every hour of the break."""

    def __init__(self):
        self.at, self.calls, self.down = 0, 0, False
        self.col = {s: i for i, s in enumerate([*META["syms"], late.BTC])}

    def price(self, s, hour):
        i = self.col[s]
        if hour >= REF:
            return float(FIX["hours"][min(hour, DAY + 7) - REF, i])
        return float(FIX["days"][60 - (REF - hour) // 24, i]) if (REF - hour) % 24 == 0 and REF - hour <= late.BETA else 1.0

    def get(self, path, **p):
        self.calls += 1
        if self.down:
            raise OSError("no connection")
        if path == "exchangeInfo":
            kind = {"contractType": "TRADIFI_PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"}
            return {"symbols": [{"symbol": s, "underlyingType": "EQUITY"} | kind for s in META["syms"]]
                    + [{"symbol": "XAUUSDT", "underlyingType": "COMMODITY"} | kind, {"symbol": "OLDUSDT", "underlyingType": "EQUITY"} | kind | {"status": "SETTLING"}]}
        if path == "ticker/bookTicker":
            return [{"symbol": s, "bidPrice": str(x), "askPrice": str(x), "bidQty": "10", "askQty": "20"}
                    for s in self.col if (x := self.price(s, self.at)) > 0]
        if path == "fundingRate":
            return [r for r in self.stamps() if r["symbol"] == p["symbol"] and r["fundingTime"] >= p["startTime"]]
        assert path == "klines" and p["interval"] == "1h"
        h0, usd = p["startTime"] // (HOUR * 1000), [*FIX["usd"], 1e9][self.col[p["symbol"]]]
        return [[h * HOUR * 1000, x, 1, 1, 1, 0, 0, usd * 14 / late.VOLUME] for h in range(h0, min(h0 + p["limit"], self.at + 1)) if (x := self.price(p["symbol"], h)) > 0]

    def stamps(self):
        rows = [{"symbol": s, "fundingTime": (REF + h) * HOUR * 1000 + 2, "fundingRate": str(FIX["fund"][h, i])}
                for s, i in self.col.items() for h in np.flatnonzero(FIX["fund"][:, i])]
        return sorted((r for r in rows if r["fundingTime"] <= self.at * HOUR * 1000 + 2), key=lambda r: r["fundingTime"])

    def pages(self, url, startTime, endTime, limit):
        assert url.endswith("/fundingRate")
        return [r for r in self.stamps() if startTime <= r["fundingTime"] <= endTime][:limit]

    def look(self, hour, late_by=20):
        self.at = hour
        late.tick(hour * HOUR + late_by)
        return bot._read(late.BOOK.file, {})


@pytest.fixture
def feed(tmp_path, monkeypatch):
    f = Feed()
    before = {d: r for d, r in late.past().items() if d < META["date"]}
    monkeypatch.setattr(late, "past", lambda: before)
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(late.cn, "get", f.get)
    monkeypatch.setattr(late.fb, "_get", f.pages)
    return f


def test_the_reviewers_break_comes_out_again(feed):
    """The five settings he had then, their result on the account, and the 200 results the next choice is made with."""
    feed.look(DAY - 40)
    assert feed.calls == 0                                       # Saturday: nothing to read
    for h in range(DAY - 24, DAY + 8):
        L = feed.look(h)
        assert L["error"] is None, L["error"]
    assert L["break"]["versions"] == late.choose(late.past()) and [late.GRID[i][:3] for i in L["break"]["versions"]] == [
        (0.015, 21, 2), (0.01, 19, 2), (0.01, 21, 2), (0.01, 21, 3), (0.015, 21, 3)]
    assert L["equity"] / 100_000 - 1 == pytest.approx(META["ret"], abs=2e-6) and L["lots"] == [] and L["skipped"] == 0
    assert L["table"][META["date"]] == pytest.approx(FIX["row"].tolist(), abs=2e-8)
    assert {round(t["opened"] / HOUR) - DAY for t in L["trades"]} == {-4, -2}  # read at 19:00 and 21:00, bought at 20:00 and 22:00
    calls = feed.calls
    feed.look(DAY + 9)
    assert feed.calls == calls                                   # the break is over and its results are kept
    s = late.status()
    assert s["tier"] == "MOONSHOT" and s["closed"] == len(L["trades"]) > 50 and s["settings"][0] == {
        "move_pct": 1.5, "read_utc": 21, "sold_utc": 2, "without_bitcoin": True}
    json.dumps(s)


def test_the_shipped_past_and_the_calendar():
    """The next break is Christmas: Thursday 21:00 UTC to Monday 28 December, with these five settings."""
    kept = late.past()
    assert len(kept) == 46 and {len(r) for r in kept.values()} == {200} and list(kept) == sorted(kept)
    sat = late.hours(pd.Timestamp("2026-12-26"))
    assert late.breaks(max(kept), sat) == [("2026-12-28", sat - 27, sat + 48)] and late.breaks(max(kept), sat - 28) == []
    assert [late.GRID[i] for i in late.choose(kept)] == [(0.01, 21, 4, True), (0.015, 21, 2, True), (0.01, 21, 3, True), (0.015, 21, 3, True), (0.01, 19, 4, True)]
    assert [b[0] for b in late.breaks("2026-11-23", sat - 29 * 24)] == ["2026-11-27"]  # Thanksgiving is a break of its own


def test_it_stays_small_and_no_name_gets_over_a_tenth(feed):
    bot._write(late.BOOK.file, late.BOOK.blank | {"equity": 200_000.0, "balance": 200_000.0, "peak": 200_000.0})
    L = feed.look(DAY - 4)
    L = feed.look(DAY - 2)
    size = {}
    for p in L["lots"]:
        size[p["sym"]] = size.get(p["sym"], 0) + p["size"]
    assert L["break"]["money"] == 100_000 and max(size.values()) <= 10_000 + 1e-6 and sum(size.values()) <= 100_000 + 1e-6


def test_an_hour_slept_through_is_skipped_and_sales_come_late(feed):
    L = feed.look(DAY - 15)
    assert L["break"]["date"] == META["date"] and L["lots"] == []
    L = feed.look(DAY - 2)                                       # awake again at 22:00: the 19:00 setting is gone, the 21:00 ones trade
    assert {i for p in L["lots"] for i in p["versions"]} == {i for i in L["break"]["versions"] if late.GRID[i][1] == 21}
    L = feed.look(DAY + 30)
    assert L["lots"] == [] and L["table"] == {} and L["trades"][0]["exits"][0]["late_min"] > 27 * 60  # sold and saved first
    L = feed.look(DAY + 31)
    assert L["skipped"] == 1 and list(L["table"]) == [META["date"]]


def test_a_break_slept_through_is_still_learned_from(feed):
    feed.look(DAY - 40)
    L = feed.look(DAY + 50)
    assert L["error"] is None and L["trades"] == [] and L["skipped"] == 5
    assert L["table"][META["date"]] == pytest.approx(FIX["row"].tolist(), abs=2e-8)


def test_a_failed_read_changes_nothing_and_is_tried_again(feed):
    feed.look(DAY - 25)
    feed.down = True
    L = feed.look(DAY - 15)
    assert "OSError" in L["error"] or "answered" in L["error"]
    assert L["break"]["date"] is None and L["seen"] == DAY - 25
    feed.down = False
    assert feed.look(DAY - 15, late_by=200)["break"]["date"] == META["date"]


def test_bitcoins_part_of_a_move_is_left_alone():
    base = {f"S{i}": (100.0, 0.0) for i in range(9)} | {"MSTR": (100.0, 2.0), late.BTC: (100.0, 1.0)}
    price = dict.fromkeys(base, 100.0) | {"MSTR": 95.0, "S0": 103.0, late.BTC: 97.0}
    assert late.signals(base, price, 0.01, True) == {"S0": (-1, pytest.approx(0.03))}
    assert set(late.signals(base, price, 0.01, False)) == {"S0", "MSTR"}
    assert late.signals(dict(list(base.items())[-4:]), price, 0.01, False) == {}  # under eight names there is no middle


def test_it_has_its_own_ledger(feed):
    feed.look(DAY - 40)
    assert late.status()["rule"] == "crypto-weekend-snapback-late" and not (bot.DIR / ws.FILE).exists()

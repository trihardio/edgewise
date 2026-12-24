"""Weekend Snapback, new exits: the same weekend as the old account's test, sold at the new hours, beside the old account."""
import pytest
from test_weekend_snapback import HOUR, feed  # noqa: F401 - a fixture

from lemma.forwardtest import bot
from lemma.forwardtest import weekend_snapback as ws
from lemma.forwardtest import weekend_snapback_exits as wx

REVIEWER = 0.08921619879937047  # c1_snapback.weekly for 21 November 2026, exits 50, 51 and 52, bought right after the reading


def look(feed, h):  # noqa: F811
    feed.look(h)
    wx.tick((feed.m["start"] + h) * HOUR + 20)
    return bot._read(wx.BOOK.file, {})


def test_the_reviewers_weekend_with_the_new_hours_and_the_old_account_as_before(feed):  # noqa: F811
    for h in range(63):
        L = look(feed, h)
        assert L["error"] is None, L["error"]
    old = bot._read(ws.FILE, {})
    assert L["equity"] / 100_000 - 1 == pytest.approx(REVIEWER, abs=2e-6) and L["lots"] == []
    assert old["equity"] / 100_000 - 1 == pytest.approx(feed.m["ret"], abs=2e-6)
    hours = lambda L: {round(e["t"] / HOUR) - feed.m["start"] for t in L["trades"] for e in t["exits"]}
    assert hours(L) == {50, 51, 52} and hours(old) == {47, 57, 62}
    entry = lambda L: [(t["symbol"], t["opened"], t["side"], t["size"]) for t in sorted(L["trades"], key=lambda t: (t["symbol"], t["opened"]))]
    assert entry(L) == entry(old)
    assert ws.status()["rule"] == ws.RULE and wx.status()["rule"] == "crypto-weekend-snapback-exits" and wx.status()["halt_pct"] == 15


def test_it_stays_small(feed):  # noqa: F811
    bot._write(wx.BOOK.file, wx.BOOK.blank | {"equity": 250_000.0, "balance": 250_000.0, "peak": 250_000.0})
    assert look(feed, 3)["weekend"]["base"] == 100_000 and bot._read(ws.FILE, {})["weekend"]["base"] == 100_000

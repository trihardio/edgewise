"""Crash Net, average of 12 (forwardtest/crash_net_all.py) against the reviewer's rebuild in round22/review_paper_gap.
scripts/research/round22/wire_crash_net_all.py makes the fixture (10 October 2025) and plays other crashes with the functions below."""
import json

import numpy as np
import pytest
from test_crash_net import BAR, Feed

from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import crash_net_all as ca

FIX = bot.ROOT / "tests/fixtures/round22/crash_net_all.npz"


class All(Feed):
    """test_crash_net's Binance, for this account. `sold` keeps every lot that was closed, with its length of holding and its lists."""

    def look(self, x, late=20):
        self.at = x
        ca.tick(x * BAR + late)
        return bot._read(ca.FILE, {})


def account(monkeypatch, folder, z):
    f = All(json.loads(str(z["meta"])), z["bars"])
    f.sold = []
    book = cn.book
    monkeypatch.setattr(bot, "DIR", folder)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(cn, "get", f.get)
    monkeypatch.setattr(ca, "choose", f.choose)
    monkeypatch.setattr(cn, "book", lambda L, gone: (book(L, gone), f.sold.extend(zip(gone, L["trades"][len(L["trades"]) - len(gone):], strict=True))))
    return f


def compare(f):
    """({(coin, depth, bar, hours, list): (the reviewer's price, last bar, return, share of the account, gapped)}, the same of the account)."""
    want = {(s, d, x, h, k): row for s, d, x, h, k, *row in f.m["want"]}
    got = {(p["sym"], p["m"], p["bar"], p["hours"], k): t for p, t in f.sold for k in p["tops"] if p["bar"] < f.m["first"] + f.m["buys"]}
    return want, got


def made(f):
    """What the compared lots made, in percent of the account."""
    return sum(t["pnl"] for p, t in f.sold if p["bar"] < f.m["first"] + f.m["buys"]) / 1_000


@pytest.fixture
def feed(tmp_path, monkeypatch):
    return account(monkeypatch, tmp_path, np.load(FIX))


def test_the_reviewers_worst_day_comes_out_again(feed):
    """The same coins, depths, bars, prices and returns for all twelve versions on 10 October 2025, and the same fall inside the day."""
    due = {i + 4 * h + 1 for i in range(feed.m["buys"]) for h in ca.HOURS}  # later on only the bars in which something is sold at market
    for i in sorted({*range(feed.m["buys"] + 1), *due}):
        L = feed.look(feed.m["first"] + i)
        assert L["error"] is None and sum(p["qty"] * p["fill"] for p in L["lots"]) <= L["balance"] * 1.001  # never above 1x
    want, got = compare(feed)
    assert len(want) > 1_000 and set(got) == set(want) and L["missed"] == []
    for k, (fill, end, ret, _, gapped) in want.items():
        assert got[k]["entry"] == pytest.approx(fill, rel=1e-6)
        assert got[k]["closed"] // BAR == end or got[k]["why"] == "target"
        if not gapped:                      # the bar opened above the resting sell: he takes the better price, the account does not
            assert got[k]["ret_pct"] / 100 == pytest.approx(ret, abs=3e-6)
    assert made(feed) == pytest.approx(100 * sum(w * r for _, _, r, w, _ in want.values()), abs=0.3)
    assert L["worst_pct"] == pytest.approx(feed.m["worst_pct"], abs=1.5) and L["killed"] is None
    assert sum(L["coins"].values()) == pytest.approx(L["balance"] - 100_000 + sum(p["cost"] for p in L["lots"]))


def test_the_orders_are_one_account_together_and_a_held_version_sits_out(feed):
    x = feed.m["first"]
    L = feed.look(x)
    s = ca.status()
    assert len(s["orders"]) == 400 and sum(o["size"] for o in s["orders"]) == pytest.approx(100_000, rel=1e-3)
    assert s["rule"] == ca.RULE and s["halt_pct"] == 67 and s["state"] == "running" and L["orders"][-1]["logged"] < (x + 1) * BAR
    o = {"sym": "AUSDT", "m": 7, "rank": 15}
    assert [(p["hours"], p["hold"], p["tops"]) for p in ca.split(o, [], 0)] == [(h, 4 * h + 1, [20, 40, 100]) for h in (1, 4, 12, 24)]
    assert [p["tops"] for p in ca.split(o | {"rank": 41}, [], 0)] == [[100]] * 4
    held = [{"sym": "AUSDT", "m": 7, "hours": 24, "tops": [40, 100]}, {"sym": "AUSDT", "m": 5, "hours": 1, "tops": [20, 40, 100]}]
    assert [p["tops"] for p in ca.split(o, held, 0)] == [[20, 40, 100]] * 3 + [[20]]   # it rose into the 20 since: only that list buys
    assert 80 * 4 * ca.units([20, 40, 100]) + 80 * 4 * ca.units([40, 100]) + 240 * 4 * ca.units([100]) == pytest.approx(400)


def test_the_daily_list_may_be_short_but_not_broken(monkeypatch):
    """100 coins from the volumes crash_net has just read. A quiet market leaves places empty; a list under 60 is an error."""
    med, asked = {f"C{i}USDT": 9e6 - i for i in range(80)} | {"SMALLUSDT": 1e6}, []

    def closed(s, interval, start, step, n, col):
        asked.append(s)
        return [100.0 + (i % 2) for i in range(n)]

    monkeypatch.setattr(cn, "volumes", lambda day: med)
    monkeypatch.setattr(cn, "closed", closed)
    assert list(ca.choose(20_810)) == [f"C{i}USDT" for i in range(80)] and len(asked) == 80
    for i in range(30):
        med[f"C{i}USDT"] = 0.0
    with pytest.raises(RuntimeError, match="only 50 coins"):
        ca.choose(20_810)

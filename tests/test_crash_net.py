"""Crash Net on paper (forwardtest/crash_net.py) against the reviewer's rebuild in round20/review_statarb."""
import json

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn

BAR = 900
FIX = np.load(bot.ROOT / "tests/fixtures/round20/crash_net.npz")
META = json.loads(str(FIX["meta"]))


class Feed:
    """Binance as it stood 20 seconds into bar `at`: closed bars whole, the running one with its open only."""

    def __init__(self, m, bars):
        self.m, self.bars, self.col, self.at, self.calls, self.down = m, bars, {s: i for i, s in enumerate(m["syms"])}, 0, 0, False

    def get(self, path, **p):
        self.calls += 1
        if self.down:
            raise OSError("no connection")
        first, s = self.m["first"], p["symbol"]
        if path == "fundingRate":
            return [{"fundingTime": t * 1000 + 3, "fundingRate": str(r)} for c, t, r in self.m["funding"]
                    if c == s and p["startTime"] <= t * 1000 <= self.at * BAR * 1000]
        out = []
        for x in range(p["startTime"] // (BAR * 1000), min(p["startTime"] // (BAR * 1000) + p["limit"], self.at + 1, first + self.m["n"])):
            row = self.bars[x - first, self.col[s]] if x >= first else [np.nan]
            if np.isfinite(row[0]):
                out.append([x * BAR * 1000, *(row if x < self.at else [row[0]] * 4)])
        return out

    def choose(self, day):
        if self.down:
            raise OSError("no connection")
        return self.m["lists"][str(day)]

    def look(self, x, late=20):
        self.at = x
        cn.tick(x * BAR + late)
        return bot._read(cn.FILE, {})


def account(monkeypatch, folder, m, bars):
    f = Feed(m, bars)
    monkeypatch.setattr(bot, "DIR", folder)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(cn, "pick", lambda x: cn.CONFIG["picks"][m["version"]])
    monkeypatch.setattr(cn, "get", f.get)
    monkeypatch.setattr(cn, "choose", f.choose)
    return f


def compare(L, m):
    """(the reviewer's trades by coin, depth and bar; the account's). The bar at 00:00 is left out: its buys were written the day before,
    with that day's coins."""
    want = {(s, d, x): (fill, end, ret, w, gapped) for s, d, x, fill, _, end, ret, w, gapped in m["want"] if x % 96}
    got = {(t["symbol"][8:-2], t["depth"], t["opened"] // BAR): t for t in L["trades"] if t["opened"] // BAR % 96}
    return want, got


@pytest.fixture
def case(tmp_path, monkeypatch):
    return lambda i: account(monkeypatch, tmp_path, META[i], FIX[META[i]["key"] + "|bars"])


@pytest.mark.parametrize("i", range(len(META)), ids=[f"{m['key']} version {m['version']}" for m in META])
def test_the_reviewers_crash_comes_out_again(case, i):
    """The same coins, depths, bars and prices, and the same result after costs and funding, on real bars."""
    f = case(i)
    for x in range(f.m["first"], f.m["first"] + f.m["n"]):
        L = f.look(x)
        assert L["error"] is None and sum(p["qty"] * p["fill"] for p in L["lots"]) <= L["balance"] * 1.001  # never above 1x
        assert L["orders"][-1]["bar"] == x + 1 and L["orders"][-1]["logged"] < (x + 1) * BAR
    want, got = compare(L, f.m)
    assert len(want) > 20 and set(got) == set(want) and L["missed"] == []
    for k, (fill, _, ret, _, gapped) in want.items():
        assert got[k]["entry"] == pytest.approx(fill) and got[k]["logged"] < got[k]["opened"]
        if not gapped:  # where the bar opened under the buy, the live sell price stays the one written with it
            assert got[k]["ret_pct"] / 100 == pytest.approx(ret, abs=2e-6)
    assert L["lots"] == [] and L["equity"] == pytest.approx(L["balance"])
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.1)
    s = cn.status()
    assert s["state"] == "running" and s["tier"] == "WIN" and len(s["orders"]) == 80 and s["closed"] == len(L["trades"])


def first_fill(m):
    return min(x for _, _, x, *_ in m["want"] if x % 96)


def test_orders_not_written_in_time_are_missed_and_never_filled(case):
    f = case(0)
    x = first_fill(f.m)
    for b in (x - 3, x - 2):
        f.look(b)                       # the last orders written are for bar x - 1; the Mac sleeps through x - 1
    L = f.look(x + 1)
    assert L["lots"] == [] and L["trades"] == [] and [r["t"] for r in L["missed"]] == [x * BAR] and L["missed"][0]["orders"] > 0
    assert L["balance"] == 100_000


def test_a_buy_written_before_the_mac_slept_fills_and_is_sold_late(case):
    f = case(0)
    x = first_fill(f.m)
    for b in (x - 2, x - 1):
        f.look(b)
    L = f.look(x + 30)
    mine = [t for t in L["trades"] if t["opened"] == x * BAR]
    assert mine and all(t["why"] == "target" or t["late_min"] == pytest.approx(26 * 15 + 20 / 60, abs=0.1) for t in mine)
    assert {t["opened"] for t in L["trades"]} == {x * BAR}      # nothing was bought while no order was written


def test_a_failed_read_changes_nothing_and_a_late_one_writes_no_order(case, monkeypatch):
    f = case(0)
    x = f.m["first"]
    before = f.look(x)
    f.down = True
    L = f.look(x + 1)
    assert "coins answered" in L["error"] and L["seen"] == before["seen"] and L["orders"] == before["orders"]
    f.down = False
    L = f.look(x + 1, late=300)
    assert L["error"] is None and [o["bar"] for o in L["orders"]] == [x + 1, x + 2]
    calls = f.calls
    f.look(x + 1, late=600)
    assert f.calls == calls                                      # one look a bar
    L = f.look(x + 2, late=899)                                  # the next bar starts before the orders can be written
    assert "before its orders" in L["error"] and L["orders"][-1]["bar"] == x + 2


def test_the_stop_rule_sells_everything_and_stops(case):
    f = case(0)
    x = first_fill(f.m)
    for b in (x - 1, x, x + 1):
        L = f.look(b)
    assert L["lots"]
    bot._write(cn.FILE, L | {"peak": 300_000.0})
    L = f.look(x + 2)
    assert L["killed"] and L["lots"] == [] and L["orders"] == [] and cn.status()["state"] == "killed"
    assert f.look(x + 3) == L


def test_the_daily_list(monkeypatch):
    """Most traded first by the 14-day median, 30 days old, no memecoin or stablecoin, and the volatility of the last 720 hours."""
    day = 20_810                                                 # 23 December 2026
    start = day * 86_400
    names = [f"C{i}USDT" for i in range(130)]
    rows = [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING", "onboardDate": 0} for s in names]
    rows += [rows[0] | {"symbol": s} for s in ("DOGEUSDT", "USDCUSDT")] + [rows[0] | {"symbol": "NEWUSDT", "onboardDate": (start - 29 * 86_400) * 1000}]

    def get(path, **p):
        if path == "exchangeInfo":
            return {"symbols": rows}
        step, i = {"1d": 86_400, "1h": 3_600}[p["interval"]], int(p["symbol"][1:-4])
        assert p["startTime"] == (start - p["limit"] * step) * 1000
        spike = 1e9 if i == 129 else 0                          # one wild day does not lift a median
        return [[p["startTime"] + k * step * 1000, 0, 0, 0, 100 * 1.01 ** (k % 2 * (i + 1)), 0, 0, 1e8 - i * 1e5 + spike * (k == 3)]
                for k in range(p["limit"])]

    monkeypatch.setattr(cn, "get", get)
    v = cn.choose(day)
    assert list(v) == names[:20]
    assert v["C4USDT"] == pytest.approx(5 * np.log(1.01), rel=1e-3)


def test_every_year_has_its_version():
    picks = cn.CONFIG["picks"]
    assert cn.pick(1_797_897_600 // BAR) == picks["2026"] and cn.pick(1_830_000_000 // BAR) == cn.pick(1_900_000_000 // BAR) == picks["2027"]


def test_10_october_2025_does_not_reach_the_stop(case):
    """The worst hour on record: about half the account gone at the lows, a small gain an hour later. A stop inside it would sell the low."""
    f = case(1)
    for x in range(f.m["first"], f.m["first"] + f.m["n"]):
        L = f.look(x)
    assert f.m["key"] == "2025-10-10" and 48 < cn.status()["worst_inside_pct"] < cn.HALT
    assert L["killed"] is None and L["equity"] > 100_000

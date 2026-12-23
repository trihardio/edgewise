"""Kick-off Short on paper (forwardtest/kickoff_short.py) against the reviewer's rebuild in round20/review_wildcard/fan_book.py."""
import json
import urllib.error
from datetime import UTC, datetime

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import kickoff_short as ks

HOUR = 3_600
FIX = np.load(bot.ROOT / "tests/fixtures/round20/kickoff_short.npz")
META = json.loads(str(FIX["meta"]))
WANT = META["want"]
BARS = {s: FIX[s] / 1e8 for s in FIX.files if s != "meta"}


class World:
    """April 2026 as the free sources would have shown it. The hour of kick-off is visible five minutes early, as the review reads it."""

    def __init__(self):
        self.now, self.down, self.limit, self.gone, self.moved = 0.0, (), 1e9, {"LAZIO": 2e9, "PORTO": 2e9, "BAR": 1776297600}, None

    def read(self, url, body=None, **q):
        if any(d in url for d in self.down):
            raise urllib.error.URLError("no answer")
        if url.startswith(ks.ESPN):
            s = next(s for s, n in ks.CLUBS.items() if url == f"{ks.ESPN}/{n}/schedule")
            return {"events": [self.event(*r) for r in META["rows"] if r[0] == s and self.shown(r, q)]}
        if url.startswith(ks.RACES):
            return {"MRData": {"RaceTable": {"Races": [{"date": d, "time": t, "raceName": "race"} for d, t in META["f1"] if url.endswith(f"{d[:4]}.json")]}}}
        if url == ks.LENDING:
            names = [s for s in (*ks.CLUBS, "ALPINE") if self.now < self.gone.get(s, 9e9)] + [f"X{i}" for i in range(100)]
            return {"data": [{"assetName": s, "specs": [{"vipLevel": "0", "borrowLimit": str(self.limit), "dailyInterestRate": "0.002"}]} for s in names]}
        s = q["symbol"].removesuffix("USDT")
        if url.endswith("/klines"):
            a = q["startTime"] // 1000
            t = [h for h in range(a, a + q["limit"] * HOUR, HOUR) if h <= self.now + 300]
            return [[h * 1000, *BARS[s][(h - META["first"]) // HOUR][:4], 0, 0, BARS[s][(h - META["first"]) // HOUR][4]] for h in t]
        p = str(self.price(s))
        return {"bids": [[p, "1e12"]], "asks": [[p, "1e12"]]}

    def price(self, s):
        for w in WANT:
            for at, p in zip((w["ko"] - 300, w["ko"] + 6 * HOUR, w["ko"] + 24 * HOUR), w["fill"], strict=True):
                if w["s"] == s and self.now == at:
                    return p
        return BARS[s][(int(self.now) - META["first"]) // HOUR][3]

    def shown(self, r, q):
        ko = datetime.fromisoformat(r[2]).timestamp()
        return ko > self.now if "fixture" in q else ko < self.now - 2 * HOUR

    def event(self, s, id_, date, season, league, side, status):
        ahead = datetime.fromisoformat(date).timestamp() > self.now
        return {"id": id_, "date": self.moved or date, "season": {"displayName": season}, "league": {"abbreviation": league}, "name": f"{s} match", "competitions": [
            {"competitors": [{"id": "0", "homeAway": "away" if side == "home" else "home"}, {"id": str(ks.CLUBS[s]), "homeAway": side}],
             "status": {"type": {"name": "STATUS_SCHEDULED" if ahead else status}}}]}


@pytest.fixture
def world(tmp_path, monkeypatch):
    w = World()
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(ks, "read", w.read)
    monkeypatch.setattr(ks, "SEED", META["memory"])
    return w


def go(world, t):
    world.now = t
    ks.tick(t)
    return bot._read(ks.FILE, {})


def start(world, money=100.0):
    bot._write(ks.FILE, ks.BLANK | {"equity": money, "balance": money, "peak": money})
    return go(world, META["memory"][-1][1] + 8 * HOUR)


def day(w):
    return datetime.fromtimestamp(w["ko"], UTC).date()


def test_two_weeks_of_the_review_come_out_again(world):
    """Every match from 5 to 19 April 2026: the same forecasts, the same trades at the same sizes, the same return on each after costs."""
    L, sold = start(world), {}
    for t in sorted({t for w in WANT for t in (w["ko"] - HOUR, w["ko"] - 300, w["ko"] + 6 * HOUR, w["ko"] + 24 * HOUR)}):
        before, had = L["equity"], len(L["lots"])
        L = go(world, t)
        assert L["error"] is None
        sold |= {(p["s"], p["ko"], p["hours"]): p["size"] / before for p in L["lots"] if p["opened"] == t}
        assert had or len(L["lots"]) >= had
    log = {(r["s"], r["ko"]): r for r in L["log"]}
    for w in WANT:
        r = log[w["s"], w["ko"]]
        assert r["kind"] == w["kind"]
        if w["ok"]:
            assert r["expected_pct"]["6"] == pytest.approx(100 * w["p6"], abs=6e-4) and r["expected_pct"]["24"] == pytest.approx(100 * w["p24"], abs=6e-4)
        else:
            assert "cannot be borrowed" in r["action"]
    by_hour = lambda size: {(ko, h): sum(v for (_, k, x), v in size.items() if (k, x) == (ko, h)) for _, ko, h in size}
    want = {(w["s"], w["ko"], h): w[f"w{h}"] for w in WANT for h in (6, 24) if w[f"w{h}"] > 0}
    assert len(want) == 13  # three clubs kicked off together on 14 April: the last of them finds the day full, and who is last is chance
    assert by_hour(sold) == pytest.approx(by_hour(want), rel=2e-3)
    gain = {(w["s"], w["ko"], h): w[f"g{h}"] for w in WANT for h in (6, 24)}
    assert len(L["trades"]) == len(sold)
    for t in L["trades"]:
        assert t["ret_pct"] == pytest.approx(100 * gain[t["symbol"][8:-4], t["ko"], t["hours"]], abs=1e-3)


def first(world, money=5_000.0):
    """The ledger just before the biggest trade of the two weeks, and that match."""
    w = max((w for w in WANT if w["w6"] and w["w24"]), key=lambda w: w["w6"] + w["w24"])
    start(world, money)
    go(world, w["ko"] - 2 * HOUR)
    return w


def test_the_borrow_limit_caps_the_trade_and_is_logged_as_not_confirmed(world):
    w = first(world)
    world.limit = 500.0
    L = go(world, w["ko"] - 300)
    r = next(r for r in L["log"] if (r["s"], r["ko"]) == (w["s"], w["ko"]))
    h = w["ko"] // HOUR * HOUR
    size = sum(p["size"] for p in L["lots"] if p["s"] == w["s"])
    assert size == pytest.approx(500 * BARS[w["s"]][(h - META["first"]) // HOUR][0]) and size < r["wanted"]
    assert r["action"] == "sold" and r["borrow"] == "borrow not confirmed" and r["limit"] == 500 and r["list_answered"]
    s = ks.status()
    assert s["positions"][0]["qty"] < 0 and s["equity"] < 5_000 and abs(s["return_pct"]) < 1


def test_a_token_off_the_list_is_not_sold(world):
    w = first(world)
    world.gone[w["s"]] = 0
    L = go(world, w["ko"] - 300)
    assert "cannot be borrowed" in next(r for r in L["log"] if r["s"] == w["s"] and r["ko"] == w["ko"])["action"]
    assert w["s"] not in {p["s"] for p in L["lots"]}


def test_a_match_moved_at_the_last_minute_is_not_sold(world):
    w = first(world)
    world.moved = "2026-04-30T19:00Z"
    L = go(world, w["ko"] - 300)
    assert "moved" in L["log"][-1]["action"] and not L["lots"]


def test_sources_that_do_not_answer_leave_the_trade_open_and_a_missed_match_is_never_sold_late(world):
    w = first(world)
    world.down = ("/klines",)
    L = go(world, w["ko"] - 300)
    assert not L["lots"] and "enter" in L["error"]
    world.down = (ks.LENDING,)  # the list alone is down: sold on the last limits, and the log says so
    L = go(world, w["ko"] - 300)
    n = len(L["lots"])
    assert n and L["log"][-1]["list_answered"] is False and L["error"] is None
    world.down = ("/depth", ks.ESPN)
    L = go(world, w["ko"] + 7 * HOUR)
    assert len(L["lots"]) == n and not L["trades"] and "cover" in L["error"]
    world.down = ()
    L = go(world, w["ko"] + 7 * HOUR + 60)
    assert {p["hours"] for p in L["lots"]} == {24} and {(t["late_min"], t["hours"]) for t in L["trades"]} == {(61, 6)}
    late = next(x for x in WANT if x["ko"] > w["ko"] + 30 * HOUR)
    L = go(world, late["ko"] + 60)
    assert [r["action"][:6] for r in L["log"] if r["s"] == late["s"] and r["ko"] == late["ko"]] == ["missed"]


def test_before_a_kick_off_on_the_hour_the_last_price_stands_in():
    h = 1_000 * HOUR
    bars = {h - i * HOUR: (2.0, 2.2, 1.9, 2.1, 50.0) for i in range(1, 721)}
    btc = {h - i * HOUR: (100.0, 0.0, 0.0, 110.0, 0.0) for i in range(1, 73)}
    x, at = ks.facts({"s": "PSG", "ko": h, "kind": "uclko", "home": True}, bars, btc, [["PSG", h - 13 * HOUR, 0.03], ["PSG", h - 11 * HOUR, 0.5]])
    assert at["price"] == 2.1 and at["tick"] == pytest.approx(0.1) and at["v24"] == 1_200
    assert x[7] == pytest.approx(2.1 / 2 - 1.1) and x[13] == x[14] == 0.03
    with pytest.raises(RuntimeError, match="hours arrived"):
        ks.facts({"s": "PSG", "ko": h, "kind": "uclko", "home": True}, {}, btc, [])

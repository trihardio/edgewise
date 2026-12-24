"""Venue Fade, average of 128 (forwardtest/venue_fade_all.py) against the reviewer's rebuild in round22/review_paper_gap.
scripts/research/round22/wire_venue_fade_all.py makes the fixture and plays a whole year with the Feed below."""
import json
import math

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import venue_fade as vf
from lemma.forwardtest import venue_fade_all as va

DAY, HOUR = 86_400, 3_600
FIX = bot.ROOT / "tests/fixtures/round22/venue_fade_all.npz"


class Feed:
    """Binance, the venues and the clock, from hourly paths: {event}|coin holds open, high, close and funding of the 721 hours from the
    entry, {day}|hedge the value of the basket bought that day, given here as ten coins that all move like it."""

    def __init__(self, z, monkeypatch, folder):
        self.meta, self.now = json.loads(str(z["meta"])), 0.0
        self.coin = {i: z[f"{i}|coin"].astype(float) for i in range(len(self.meta["events"]))}
        self.hedge = {d: z[f"{d}|hedge"].astype(float) for d in {e["day"] for e in self.meta["events"]}}
        self.fails = set()
        for name, fn in {"listed": self.listed, "candles": self.candles, "dollars": lambda v, m: 1.0, "perps": self.perps}.items():
            monkeypatch.setattr(vf, name, fn)
        monkeypatch.setitem(vf.BLANK, "known", {v: [] for v in vf.WAIT})
        monkeypatch.setattr(vf, "arm", lambda day: None)
        monkeypatch.setattr(vf, "SAME_PRICE", math.inf)                       # the match by price is venue_fade's own test
        monkeypatch.setattr(vf, "OPEN", {})
        monkeypatch.setattr(vf.cr, "ranks", lambda m: ["-"] * 40 + [f"H{int(self.now // DAY)}_{i}USDT" for i in range(10)])
        monkeypatch.setattr(vf.fb, "prices", self.prices)
        monkeypatch.setattr(vf.fb, "_klines", self.klines)
        monkeypatch.setattr(vf.fb, "paid", self.paid)
        monkeypatch.setattr(vf.ls, "minutes", self.minutes)
        monkeypatch.setattr(vf.ls, "funding", self.funding)
        monkeypatch.setattr(bot, "DIR", folder)
        monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
        monkeypatch.setattr(bot, "lid_closed", lambda: False)

    def listed(self, venue):
        return {e["coin"]: f"{venue}-{e['coin']}" for e in self.meta["events"]
                if e["venue"] == venue and (e["day"] - vf.WAIT[venue]) * DAY <= self.now}

    def candles(self, venue, market, count=200):
        day = next(e["day"] for e in self.meta["events"] if e["venue"] == venue and market == f"{venue}-{e['coin']}")
        return [(day - vf.WAIT[venue], 1.0)]

    def perps(self):
        return {s: 0 for s in self.prices()} | {e["sym"]: 0 for e in self.meta["events"] if e["day"] * DAY > self.now}

    def path(self, sym, hour):
        """The hour's row (open, high, close, funding) of a coin, from any event that covers it."""
        for i, e in enumerate(self.meta["events"]):
            if e["sym"] == sym and 0 <= (k := hour - e["day"] * 24) < len(self.coin[i]) and np.isfinite(self.coin[i][k, 0]):
                return self.coin[i][k]
        return None

    def prices(self):
        if "prices" in self.fails:
            raise OSError("down")
        hour = int(self.now // HOUR)
        out = {e["sym"]: r[0] for e in self.meta["events"] if (r := self.path(e["sym"], hour)) is not None}
        out |= {e["sym"]: 1.0 for e in self.meta["events"] if e["sym"] not in out and hour < e["day"] * 24}
        return out | {f"H{d}_{i}USDT": v[k] for d, v in self.hedge.items() if 0 <= (k := hour - d * 24) < len(v) for i in range(10)}

    def klines(self, sym, days):
        e = next(e for e in self.meta["events"] if (e["sym"], e["day"]) == (sym, int((self.now + 600) // DAY)))
        return [[(e["day"] - d) * DAY * 1000, 1.0, 0, 0, 1 + e["jump"], 0, 0, e["qv"] / 3] for d in (3, 2, 1)]

    def paid(self, held, since, now):
        """The review charges the hedge a flat 0.03% a day."""
        return {s: [{"fundingTime": d * DAY * 1000, "fundingRate": 3e-4} for d in range(int(since // DAY), int(now // DAY) + 1)] for s in held}

    def minutes(self, venue, sym, a, b):
        """An hourly bar as two candles: its first price on the hour, the rest half an hour later."""
        out = []
        for h in range(a // 60, b // 60 + 1):
            if (r := self.path(sym, h)) is not None:
                o, hi, c, _ = r
                out += [x for x in ((h * 60, o, o, o, o), (h * 60 + 30, o, hi, o, c)) if a <= x[0] < b]
        return out

    def funding(self, venue, sym, a, b):
        hours = range(math.ceil(a / HOUR / 1000), b // (HOUR * 1000) + 1)
        return [(h * HOUR * 1000, r[3]) for h in hours if (r := self.path(sym, h)) is not None and r[3]]

    def at(self, now, m=va):
        self.now = now
        m.tick(now)
        return bot._read(m.FILE, {})

    def midnight(self, day, m=va):
        """23:50, the prices of 00:00:05, and the loop that comes at 00:21."""
        self.at(day * DAY - 590, m)
        self.now = day * DAY + 5
        vf.OPEN[day] = (self.now, self.prices())
        return self.at(day * DAY + 1_260, m)

    def play(self, step=1):
        """Every day of the events; returns {day: equity just after 00:00}, and the last ledger."""
        first, last = min(self.hedge), max(self.hedge) + 31
        equity = {}
        for d in range(first, last + 1):
            L = self.midnight(d)
            equity[d] = L["days"][-1]["equity"]
            assert L["error"] is None and L["last"] == d * DAY + 5, (d, L["error"], L["last"])
            for h in range(step, 24, step):
                if any(p["d"] < 1 for p in L["shorts"]):
                    L = self.at(d * DAY + h * HOUR + 200)
        return equity, L


@pytest.fixture
def feed(tmp_path, monkeypatch):
    return Feed(np.load(FIX), monkeypatch, tmp_path)


def test_the_reviewers_month_comes_out_again(feed):
    """The same coins, sizes, stops and exits, and the same account after costs and funding, as his 128 versions."""
    equity, L = feed.play(step=2)
    got = np.array([equity[d] for d in sorted(equity)]) / 100_000
    want = np.concatenate([[1.0], np.cumprod(1 + np.array(feed.meta["want"]))])[:len(got)]
    assert np.abs(got - want).max() < 1e-3, (got[-1], want[-1])
    assert np.corrcoef(np.diff(got), np.diff(want))[0, 1] > 0.999
    assert L["shorts"] == [] and L["positions"] == {} and L["missed"] == 0
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)
    assert {t["opened"] % DAY for t in L["trades"]} == {5} and any(t["fills"][-1]["why"] == "stop" for t in L["trades"])
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.5)


def test_the_parts_of_a_coin_and_a_full_version_sits_out():
    L = {"shorts": []}
    size = lambda venue, jump: sum(p["size"] for p in va.lots(L, {"venue": venue, "sym": "AUSDT", "jump": jump}, 10_000.0, 100))
    assert va.VERSIONS == 128 and (size("upbit", 0.2), size("upbit", 0.05), size("coinbase", 0.2)) == (7_500, 3_750, 2_500)
    e = {"venue": "upbit", "sym": "AUSDT", "jump": 0.2}
    stop, free = va.lots(L, e, 10_000.0, 100)
    assert (stop["d"], free["d"], stop["until"]) == (0.3, va.NEVER, 103) and stop["hedge"] == stop["size"] / 2
    L["shorts"] = [p | {"sym": "AUSDT"} for p in (stop, free)]
    assert "already holds AUSDT" in va.lots(L, e, 10_000.0, 101)
    again = va.lots(L, e | {"venue": "bithumb"}, 10_000.0, 101)             # only the versions that never look at Upbit take it once more
    assert {va.VOTES[i][0][0] for p in again for g in p["legs"] for i in g["who"]} == {"bithumb"} and sum(p["size"] for p in again) == 2_500
    L["shorts"] = [stop | {"sym": f"C{i}USDT"} for i in range(vf.SLOTS)]    # ten places taken in the versions with a stop
    assert [p["d"] for p in va.lots(L, e, 10_000.0, 101)] == [va.NEVER]


def test_each_quarter_is_bought_back_on_its_day_with_its_hedge(feed):
    """The first coin alone: four parts out after 3, 7, 14 and 30 days at the price of 00:00:05, and the hedge shrinks with them."""
    e = min(feed.meta["events"], key=lambda e: e["day"])
    feed.meta["events"] = [e]
    feed.coin = {0: np.tile([10.0, 10.0, 10.0, 0.0], (721, 1))}             # its price stands still
    d, whole = e["day"], sum(p["size"] for p in va.lots({"shorts": []}, e, 10_000.0, e["day"]))
    held = {}
    for day in range(d, d + 31):
        L = feed.midnight(day)
        s = va.status()
        held[day - d] = round(sum(-p["qty"] * 10 for p in s["positions"] if p["side"] == "short") / whole, 6)
        assert sum(q["qty"] for q in L["positions"].values()) == pytest.approx(whole / 2 * held[day - d], abs=1e-3)
    assert [held[k] for k in (0, 2, 3, 6, 7, 13, 14, 29, 30)] == [1, 1, 0.75, 0.75, 0.5, 0.5, 0.25, 0.25, 0]
    assert len(s["trades"]) == 2 and {t["stop_pct"] for t in s["trades"]} == {30.0, None} and s["halt_pct"] == 15 and s["tier"] == "WIN"
    assert [f["t"] for f in s["trades"][0]["fills"]] == [(d + k) * DAY + 5 for k in (3, 7, 14, 30)]
    assert sum(t["hedge_pnl"] for t in s["trades"]) == pytest.approx(sum(L["coins"].values()) - sum(t["pnl"] for t in s["trades"]), abs=60)


def test_a_failed_entry_is_tried_again_at_the_price_of_midnight(feed, monkeypatch):
    """The hedge list fails while the shorts were looked at already: the money is right when it works five minutes later."""
    d = min(feed.hedge)
    feed.at(d * DAY - 590)
    feed.now = d * DAY + 5
    vf.OPEN[d] = (feed.now, feed.prices())
    ranks = vf.cr.ranks
    monkeypatch.setattr(vf.cr, "ranks", lambda m: [])
    L = feed.at(d * DAY + 300)
    assert "hedge basket" in L["error"] and L["shorts"] == [] and L["daily"] == d and len(vf.planned(L, d * DAY + 300)) == 1
    monkeypatch.setattr(vf.cr, "ranks", ranks)
    L = feed.at(d * DAY + 700)
    assert L["error"] is None and {p["opened"] for p in L["shorts"]} == {d * DAY + 5}
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)

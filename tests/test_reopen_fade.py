"""Reopen Fade on paper (forwardtest/reopen_fade.py) against the review's rebuild in round21/review_coin_calendar: the same notices and perps, and
three real trades of 2026 from the notice to the close."""
import html
import json
import re
from datetime import UTC, datetime

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import event_notices as en
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import reopen_fade as rf
from lemma.forwardtest import upgrade_fade as uf

HOUR = 3_600
FIX = np.load(bot.ROOT / "tests/fixtures/round21/reopen_fade.npz")
META = json.loads(str(FIX["meta"]))
CASES = {c["sym"]: c for c in META["trades"]}


def test_the_words_find_the_reviews_notices_and_perps():
    for _, kind, title, trading, want in META["titles"]:
        assert rf.kind(title) == kind, title
        got = [s for _, s in rf.perps(title, kind, {"binance": trading, "gone": [], "bybit": []})]
        assert sorted(got) == sorted(want), title
    assert len(META["titles"]) > 100
    for no in ("Binance Will Support the Mantra (OM) Token Swap", "Binance Has Completed the Wallet Maintenance for Solana (SOL)",
               "KuCoin Token Swap Campaign Completed: Win Rewards", "Binance Will Support the Integration of Lista (LISTA) on Ethereum"):
        assert rf.kind(no) is None


class World:
    """The three exchanges' notices and prices of one case."""

    def __init__(self, case):
        self.c, self.now, self.down = case, 0.0, set()
        k = case["sym"]
        self.open, self.fund, self.volume, self.all = (FIX[f"{k}_{x}"].astype(float) for x in ("open", "fund", "volume", "all"))
        self.lo = case["h"] - 720

    def fetch(self, url):
        c, mine = self.c, lambda ven: self.now >= self.c["t"] and self.c["src"].startswith(ven)
        ven = "binance" if "t.me" in url else "kucoin" if "kucoin" in url else "okx"
        if ven in self.down:
            raise OSError("no connection")
        rows = [(self.now - 40 * 86_400, "Older notice"), *([(c["t"], c["title"])] if mine(ven) else [])]
        if ven == "binance":
            return "".join(f'<div data-post="binance_announcements/{i + 1}"><div class="tgme_widget_message_text js-x" dir="auto"><b>{html.escape(x)}</b><br/><br/>More'
                           f'</div><time datetime="{datetime.fromtimestamp(t, UTC).isoformat()}" class="time">x</time></div>' for i, (t, x) in enumerate(rows))
        if ven == "kucoin":
            return json.dumps({"code": "200000", "data": {"totalPage": 1, "items": [{"cTime": t * 1000, "annTitle": x} for t, x in rows]}})
        return json.dumps({"code": "0", "data": [{"details": [{"businessPTime": str(int(t * 1000)), "title": x} for t, x in rows]}]})

    def hours(self, ven, sym, first, n):
        h0, out = self.c["h"], {}
        if sym == self.c["sym"]:
            out = {h: (self.open[0][h - self.lo], self.volume[h - self.lo]) for h in range(max(first, self.lo), first + n) if self.volume[h - self.lo] > 0}
        elif sym in self.c["all"]:
            was, now, traded = self.all[:, self.c["all"].index(sym)]
            out = {h: (was if h < h0 else now, traded if h == h0 - 1 else 0.0) for h in range(first, first + n)}
        return {h: v for h, v in out.items() if np.isfinite(v[0]) and h * HOUR <= self.now}

    def prices(self, L, more=False):
        i = int(self.now // HOUR) - self.lo
        return {"binance": {s: self.open[j][i] for j, s in enumerate(self.c["use"])}, "bybit": {}}

    def funding(self, L, now):
        first = self.c["h"]
        return {("binance", s): [((first + i) * HOUR, r, None) for i, r in enumerate(self.fund[j]) if r and (first + i) * HOUR <= now]
                for j, s in enumerate(self.c["use"])}


@pytest.fixture
def world(tmp_path, monkeypatch):
    def start(sym):
        w = World(CASES[sym])
        monkeypatch.setattr(bot, "DIR", tmp_path)
        monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
        monkeypatch.setattr(bot, "lid_closed", lambda: False)
        monkeypatch.setattr(rf.time, "sleep", lambda s: None)
        monkeypatch.setattr(en, "fetch", w.fetch)
        monkeypatch.setattr(en, "names", lambda: {"binance": w.c["all"], "gone": [], "bybit": []})
        monkeypatch.setattr(fb, "coins", lambda: w.c["all"])
        monkeypatch.setattr(fb, "_many", lambda f, syms: {s: f(s) for s in syms})
        for name in ("hours", "prices", "funding"):
            monkeypatch.setattr(uf, name, getattr(w, name))
        return w
    return start


def run(w, first, last):
    for h in range(w.c["h"] + first, w.c["h"] + last + 1):
        w.now = h * HOUR + 30
        rf.tick(w.now)
    return bot._read(rf.FILE, {})


@pytest.mark.parametrize("sym", list(CASES))
def test_the_reviewers_trade_comes_out_again(world, sym):
    """From the notice pages: the same hour, shares and hedge for the five settings, and the same result after costs and funding."""
    w = world(sym)
    L = run(w, -2, 168)
    assert not L["error"] and not L["lots"] and len(L["events"]) == 1
    got = {s: (share, t) for t in L["trades"] for s, share in t["settings"].items()}
    assert got.keys() == w.c["want"].keys()
    for s, (share, net) in w.c["want"].items():
        assert got[s][0] == pytest.approx(share, abs=1e-4), s
        # this account charges the way out on the dollars it began with, the review on what they had become
        assert got[s][1]["ret_pct"] / 100 == pytest.approx(net, abs=1e-3), s
        assert int(got[s][1]["opened"] // HOUR) == w.c["h"]
    assert L["equity"] / fb.EQUITY0 - 1 == pytest.approx(sum(a * b for a, b in w.c["want"].values()) / 5, abs=5e-4)
    s = rf.status()
    assert s["tier"] == "MOONSHOT" and s["halt_pct"] == 15 and s["closed"] == len(L["trades"]) and s["next"] == []


def test_one_silent_exchange_is_an_error_and_not_a_quiet_day(world):
    w = world("ZROUSDT")
    w.down = {"binance"}
    L = run(w, 0, 1)
    assert "binance notices" in L["error"] and not L["lots"] and L["entered"] is None
    w.down = set()
    L = run(w, 2, 2)                                       # two hours late, which the review allows
    assert not L["error"] and L["lots"] and L["lots"][0]["late_h"] == pytest.approx(2, abs=0.02)


def test_a_day_late_is_missed_and_a_dead_perp_is_left_alone(world):
    w = world("SOLVUSDT")
    run(w, -30, -29)                                       # the account exists, then the Mac sleeps past the notice
    L = run(w, 30, 30)
    assert not L["lots"] and "late" in L["missed"][0]["why"]
    assert run(w, 31, 31)["missed"] == L["missed"]         # counted once


def test_a_perp_without_volume_is_not_shorted(world, monkeypatch):
    w = world("SOLVUSDT")
    monkeypatch.setattr(uf, "hours", lambda ven, sym, first, n: {h: (o, 0.0 if sym == "SOLVUSDT" else q) for h, (o, q) in w.hours(ven, sym, first, n).items()})
    L = run(w, 0, 0)
    assert not L["lots"] and L["events"][0]["result"] == "no trade in the last hour"


def test_a_year_without_settings_stops(world, monkeypatch):
    monkeypatch.setattr(rf, "PICKS", {"2025": []})
    assert "no settings for 2026" in run(world("ZROUSDT"), 0, 0)["error"]


def test_only_the_new_ticker_after_a_rename():
    known = {"binance": ["TONUSDT", "GRAMUSDT"], "gone": [], "bybit": []}
    assert rf.perps("Binance Has Completed the Toncoin (TON) Rebranding to Gram (GRAM)", "A", known) == [("binance", "GRAMUSDT")]
    assert not re.search("GRAM", str(rf.perps("Binance Completes Integration of Toncoin (TON) on Gram (GRAM) Network, Opens Deposits", "B", known)))

"""Team & Fund Exit on paper (forwardtest/team_fund_exit.py) against the reviewer's rebuild in round20/review_insider_crypto."""
import html
import json
import re
from datetime import UTC, datetime

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import team_fund_exit as te

FIX = np.load(bot.ROOT / "tests/fixtures/round20/team_fund_exit.npz")
M = json.loads(FIX["meta"].tobytes().decode("utf-8"))
OPEN, QV, FUND = (FIX[k].astype("float64") for k in ("O", "Q", "F"))
COL = {s: i for i, s in enumerate(M["coins"])}
FIRST, RAVE = M["first"], ("ai_9684xtpa", 3812, "RAVE")


class Feed:
    """Binance and t.me at bar `at`. 120 other perps stand still."""

    def __init__(self):
        self.at, self.calls, self.gone, self.halted, self.empty, self.silent = FIRST, [], set(), set(), False, set()
        self.posts = {ch: [tuple(p) for p in rows] for ch, rows in M["posts"].items()}

    def price(self, s, b=None):
        return OPEN[(self.at if b is None else b) - M["start"], COL[s]] if s in COL else 1.0

    def get(self, path, **p):
        self.calls.append(path)
        if self.empty:
            return {"symbols": []} if path == "exchangeInfo" else []
        names = [s for s in [*M["coins"], *(f"X{i}USDT" for i in range(120))] if s not in self.gone]
        if path == "exchangeInfo":
            return {"symbols": [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"} for s in names]}
        if path == "ticker/bookTicker":
            return [{"symbol": s, "bidPrice": self.price(s), "askPrice": self.price(s), "bidQty": 1, "askQty": 1} for s in names
                    if s not in self.halted and self.price(s) > 0]
        if p["symbol"] in self.gone:
            return []
        i, b0 = COL[p["symbol"]], p["startTime"] // (te.BAR * 1000)
        if path == "fundingRate":
            return [{"fundingTime": (b + 1) * te.BAR * 1000 + 3, "fundingRate": FUND[b - M["start"], i], "markPrice": self.price(p["symbol"], b)}
                    for b in range(b0, self.at)]
        return [[b * te.BAR * 1000, self.price(p["symbol"], b), 0, 0, 0, 0, 0, QV[b - M["start"], i]]
                for b in range(max(b0, M["start"]), min(b0 + p["limit"], self.at + 1)) if self.price(p["symbol"], b) > 0]

    def page(self, channel, before=None):
        """The markup of t.me/s, 20 posts a page."""
        self.calls.append(channel)
        if channel in self.silent:
            return "<html>Too many requests</html>"
        rows = [p for p in self.posts[channel] if p[0] <= self.at * te.BAR + 60 and (before is None or p[1] < before)][-20:]
        return "".join(
            f'<div class="tgme_widget_message" data-post="{channel}/{i}"><div class="tgme_widget_message_text js-message_text" dir="auto">'
            f'{html.escape(x).replace(chr(10), "<br/>")}</div><a><time datetime="{datetime.fromtimestamp(t, UTC).isoformat()}" class="time">12:00'
            "</time></a></div>" for t, i, x in rows)

    def look(self, b, late=20):
        self.at = b
        te.tick(b * te.BAR + late)
        return bot._read(te.FILE, {})


@pytest.fixture
def feed(tmp_path, monkeypatch):
    f = Feed()
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(te.cn, "get", f.get)
    monkeypatch.setattr(te, "page", f.page)
    monkeypatch.setattr(te.time, "sleep", lambda s: None)
    return f


def play(feed, to, start=FIRST):
    """Every look from `start` up to and including `to`: the ledgers after each."""
    out = []
    for b in range(start, to + 1):
        out.append(feed.look(b))
        assert out[-1]["error"] is None, out[-1]["error"]
    return out


def coins(L):
    return {t["legs"][0]["sym"] for t in L["open"]}


def rave_bar():
    return next(b for b, s in M["trades"] if s == "RAVEUSDT")


def test_the_reader_finds_the_reviewers_posts():
    got = {(ch, i, c) for ch, rows in M["posts"].items() for _, i, x in rows for c in te.CHANNELS[ch](x)}
    want = {tuple(e) for e in M["events"]}
    first = {ch: rows[0][1] for ch, rows in M["posts"].items()}  # stands before the window, only to end the paging
    assert {g for g in got if g[1] != first[g[0]]} == want and len(want) >= 10
    assert sum(map(len, M["posts"].values())) > 2 * len({w[:2] for w in want})


def test_april_2026_comes_out_as_in_the_review(feed):
    """Same trades at the same opens, and the same account after every look."""
    L, eq, opened = {}, [], set()
    for b in range(FIRST, M["end"] + 1):
        feed.silent = set(te.CHANNELS) if b >= M["stop"] else set()  # the fixture's posts end here; the held trades run out
        L = feed.look(b)
        assert L["seen"] == b and not L["killed"]
        eq.append(L["equity"] / te.fb.EQUITY0)
        opened |= {(int(t["opened"]) // te.BAR, t["legs"][0]["sym"]) for t in L["open"]}
    assert sorted(opened) == sorted((b, s) for b, s in M["trades"]) and len(opened) == 7
    assert eq == pytest.approx(list(FIX["equity"]), rel=1e-4)
    assert sum(L["coins"].values()) == pytest.approx(L["balance"] - te.fb.EQUITY0)
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - te.fb.EQUITY0, abs=0.5)
    s = te.status()
    assert s["tier"] == "WIN" and s["state"] == "running" and s["halt_pct"] == 28 and s["closed"] == len(L["trades"]) == 7
    assert set(s) >= set(te.ws.status()) - {"spreads", "skipped_hours"}


def test_a_hash_before_an_exchange_does_not_hide_the_post(monkeypatch):
    text = next(x for _, i, x in M["posts"][RAVE[0]] if i == RAVE[1])
    assert "#Bitget" in text and te.chinese(text) == ["RAVE"]
    monkeypatch.setattr(te, "HASH", re.compile("(?!)"))
    assert te.chinese(text) == []


def test_rave_wipes_out_the_account_without_the_stop(feed, monkeypatch):
    monkeypatch.setattr(te, "STOP", 1e9)
    monkeypatch.setattr(te, "HALT", 1e9)
    low = min(L["equity"] for L in play(feed, M["stop"] - 1))
    assert low < 0


def test_the_stop_closes_rave_and_its_hedge_at_the_next_open(feed):
    looks = play(feed, rave_bar() + 30)
    entry = feed.price("RAVEUSDT", rave_bar())
    seen = next(b for b in range(rave_bar() + 1, M["end"]) if feed.price("RAVEUSDT", b) > 1.5 * entry)
    assert "RAVEUSDT" in coins(looks[seen - FIRST]) and "RAVEUSDT" not in coins(looks[seen + 1 - FIRST])
    t = next(t for t in looks[-1]["trades"] if t["symbol"] == "BINANCE:RAVEUSDT.P")
    assert [(x["why"], x["halves"]) for x in t["exits"]] == [("stop", 2)] and t["exits"][0]["price"] == pytest.approx(feed.price("RAVEUSDT", seen + 1))
    assert -100 < t["ret_pct"] < -50 and looks[-1]["equity"] > 90_000
    assert looks[-1]["busy"]["RAVE"] == rave_bar() + 84                                    # not shorted again before the 14 days are over


def test_the_coins_sold_are_never_resized(feed):
    """A short that goes wrong grows with the price, and holding it costs no trades."""
    b = rave_bar()
    looks = play(feed, b + 3)
    first, last = (next(t for t in looks[x - FIRST]["open"] if t["legs"][0]["sym"] == "RAVEUSDT") for x in (b, b + 3))
    assert [x["qty"] for x in first["legs"]] == [x["qty"] for x in last["legs"]] and first["cost"] == last["cost"]
    leg, sizes = last["legs"][0], [abs(x["qty"]) * x["entry"] / first["size"] for x in first["legs"]]
    assert sizes == pytest.approx([1.0, 0.5, 0.5]) and first["size"] == pytest.approx(0.1 * looks[b - FIRST]["equity"], rel=0.002)
    assert leg["price"] == pytest.approx(feed.price("RAVEUSDT", b + 3))


def test_an_empty_answer_leaves_every_position_alone(feed):
    before = play(feed, rave_bar())[-1]
    for wrong in ("empty", "halted"):
        setattr(feed, wrong, True if wrong == "empty" else {"RAVEUSDT"})               # nothing at all; or one coin is missing from the quotes
        L = feed.look(rave_bar() + 1, late=20 if wrong == "empty" else 200)
        assert L["error"] and L["open"] == before["open"] and L["balance"] == before["balance"] and L["seen"] == rave_bar()
        setattr(feed, wrong, False if wrong == "empty" else set())
    L = feed.look(rave_bar() + 1, late=400)
    assert L["error"] is None and L["seen"] == rave_bar() + 1 and coins(L) >= {"RAVEUSDT"}


def test_a_silent_channel_is_an_error_but_never_holds_up_the_stop(feed):
    play(feed, rave_bar())
    feed.silent = {"OnchainLens"}
    for b in range(rave_bar() + 1, rave_bar() + 31):
        L = feed.look(b)
        assert "OnchainLens" in L["error"] and L["posted"] == rave_bar()
    assert "RAVEUSDT" not in coins(L) and L["trades"][-1]["exits"][-1]["why"] == "stop"


def test_a_coin_that_binance_drops_closes_at_its_last_price(feed):
    play(feed, rave_bar())
    feed.gone = {"RAVEUSDT"}
    for b in range(rave_bar() + 1, rave_bar() + 85):
        feed.silent = set(te.CHANNELS)
        L = feed.look(b)
    t = next(t for t in L["trades"] if t["symbol"] == "BINANCE:RAVEUSDT.P")
    assert [x["why"] for x in t["exits"]] == ["time", "time"] and t["exits"][0]["price"] == t["entry"]


def test_a_mac_that_slept_takes_a_days_posts_and_no_older_ones(feed):
    b = rave_bar()
    feed.look(b - 3)
    L = feed.look(b + 5)
    assert "RAVEUSDT" in coins(L) and L["skipped"] == 1 and next(t for t in L["open"] if t["legs"][0]["sym"] == "RAVEUSDT")["late"] == 5
    (bot.DIR / te.FILE).unlink()
    feed.look(b - 3)
    L = feed.look(b + 7)
    assert "RAVEUSDT" not in coins(L) and L["skipped"] == 3


def test_one_look_every_four_hours_and_a_coin_is_shorted_once(feed):
    b = rave_bar()
    play(feed, b)
    n = len(feed.calls)
    assert feed.look(b, late=9_000)["seen"] == b and len(feed.calls) == n
    t, _, x = next(p for p in feed.posts["ai_9684xtpa"] if p[1] == 3812)
    feed.posts["ai_9684xtpa"] = [p for p in feed.posts["ai_9684xtpa"] if p[1] <= 3812] + [(t + te.BAR, 3813, x)]
    L = feed.look(b + 1)
    assert [s["refused"] for s in L["signals"] if s["post"].endswith("/3813")] == ["already traded in the last 14 days"]
    assert sum(t["legs"][0]["sym"] == "RAVEUSDT" for t in L["open"]) == 1


def test_the_accounts_stop_rule_sells_everything(feed, monkeypatch):
    monkeypatch.setattr(te, "HALT", 0.5)
    for b in range(FIRST, M["stop"]):
        L = feed.look(b)
        if L["killed"]:
            break
    assert L["killed"] and L["open"] == [] and L["positions"] == {} and L["equity"] == pytest.approx(L["balance"])
    n = len(feed.calls)
    feed.look(b + 1)
    assert len(feed.calls) == n and te.status()["state"] == "killed"

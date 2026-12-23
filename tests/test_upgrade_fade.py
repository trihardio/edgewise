"""Upgrade Fade on paper (forwardtest/upgrade_fade.py, event_notices.py) against the reviewer's rebuild in round20/review_wildcard: three real
weeks of October 2026, from the notice texts to the closed trades. tests/test_prize_fade.py uses this file's exchange."""
import copy
import json
import re

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import event_notices as en
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import listing_short as ls
from lemma.forwardtest import small_coin_carry as scc
from lemma.forwardtest import upgrade_fade as uf
from lemma.screener import crypto

HOUR, DAY = 3_600, 86_400
FIX = np.load(bot.ROOT / "tests/fixtures/round20/event_fades.npz")
META = json.loads(str(FIX["meta"]))
BARS = {k: FIX[k].astype(float) for k in ("open", "fund", "qv")}
AVG = FIX["avg"]
COL = {(v, s): i for i, (s, v) in enumerate(META["coins"])}
PADS = [f"PAD{i}USDT" for i in range(250)]                       # the exchanges list hundreds; the fixture holds the ones that matter


class Exchange:
    """Binance and Bybit at `now`, from the fixture's hourly bars."""

    def __init__(self):
        self.now, self.down, self.gone, self.calls = 0.0, False, set(), 0

    def row(self, ven, sym, h):
        i, j = h - META["lo"], COL.get((ven, sym))
        if j is None or not 0 <= i < len(BARS["open"]) or h * HOUR > self.now or not BARS["open"][i, j] > 0:
            return None
        return BARS["open"][i, j], BARS["qv"][i, j] * 1e3

    def names(self, ven):
        return [s for v, s in COL if v == ven and s not in self.gone] + PADS

    def price(self, ven, sym):
        r = self.row(ven, sym, int(self.now // HOUR))
        return r[0] if r else 1.0

    def bars(self, ven, sym, first, n, step=1):
        out = []
        for a in range(first, first + n * step, step):
            got = [r for h in range(a, a + step) if (r := self.row(ven, sym, h))]
            if got:
                out.append((a * HOUR * 1000, got[0][0], sum(q for _, q in got)))
        return out

    def get(self, url, **p):
        self.calls += 1
        if self.down:
            raise OSError("no connection")
        ven, path = "bybit" if "bybit" in url else "binance", url.rsplit("/", 1)[-1]
        if path == "exchangeInfo":
            return {"symbols": [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"} for s in self.names(ven)]}
        if path == "price":
            return [{"symbol": s, "price": str(self.price(ven, s))} for s in self.names(ven)]
        if path == "fundingRate":
            return [{"symbol": s, "fundingTime": h * HOUR * 1000 + 3, "fundingRate": str(BARS["fund"][h - META["lo"], j]), "markPrice": str(self.row(v, s, h)[0])}
                    for h in range(-(-p["startTime"] // (HOUR * 1000)), int(p["endTime"] // (HOUR * 1000)) + 1) for (v, s), j in COL.items()
                    if v == ven and BARS["fund"][h - META["lo"], j] and self.row(v, s, h)]
        if path == "instruments-info" and "symbol" in p:
            return {"retCode": 0, "result": {"list": [{"launchTime": str(META["first"][COL[ven, p["symbol"]]] * HOUR * 1000)}]}}
        if path == "instruments-info":
            return {"result": {"list": [{"symbol": s, "status": "Trading", "quoteCoin": "USDT", "contractType": "LinearPerpetual"} for s in self.names(ven)]}}
        if path == "tickers":
            return {"result": {"list": [{"symbol": s, "lastPrice": str(self.price(ven, s))} for s in self.names(ven)]}}
        if path == "history":
            j = COL[ven, p["symbol"]]
            return {"result": {"list": [{"fundingRateTimestamp": str(h * HOUR * 1000), "fundingRate": str(BARS["fund"][h - META["lo"], j])}
                                        for h in range(-(-p["startTime"] // (HOUR * 1000)), p["endTime"] // (HOUR * 1000) + 1) if BARS["fund"][h - META["lo"], j]]}}
        assert path == "kline" and p["interval"] == "60"
        first, born = p["start"] // (HOUR * 1000), META["first"][COL[ven, p["symbol"]]]
        rows = [(born * HOUR * 1000, 1.0, 0.0)] if first == born else self.bars(ven, p["symbol"], first, p["limit"])
        return {"retCode": 0, "result": {"list": [[str(t), str(o), 0, 0, 0, 0, str(q)] for t, o, q in rows][::-1]}}

    def klines(self, path, **p):
        self.calls += 1
        if self.down:
            raise OSError("no connection")
        assert path == "klines"
        if p["symbol"] in PADS:
            return []
        first, step = p["startTime"] // (HOUR * 1000), {"1h": 1, "1d": 24}[p["interval"]]
        if p["limit"] == 1:
            rows = [(META["first"][COL["binance", p["symbol"]]] * HOUR * 1000, 1.0, 0.0)]
        else:
            rows = self.bars("binance", p["symbol"], first, p["limit"], step)
        return [[t, str(o), 0, 0, 0, 0, 0, str(q)] for t, o, q in rows]


def store(**more):
    return {"slot": 9e9, "names": META["names"], "notices": {k: n | {"read": 1.0, "tries": 0} for k, n in copy.deepcopy(META["notices"]).items()}} | more


@pytest.fixture
def desk(tmp_path, monkeypatch):
    x = Exchange()
    x.store = store()
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(en, "STORE", tmp_path / "notices.json")
    monkeypatch.setattr(en, "load", lambda: x.store)
    for m in (crypto, fb, ls):
        monkeypatch.setattr(m, "_get", x.get)
    monkeypatch.setattr(scc, "read", x.get)
    monkeypatch.setattr(cn, "get", x.klines)
    monkeypatch.setattr(uf, "average_coin", lambda h: float(AVG[h - META["lo"] + 72] - AVG[h - META["lo"]]))  # hours h-72 to h-1
    return x


def replay(x, tick, what, late=30):
    """A look at every hour while the review holds something, or could begin to."""
    hours = {r[1] for k, rows in META["want"].items() if what in k for s in rows.values() for r in s} | {
        e["hour"] for e in en.events(x.store, what) if META["a"] <= e["hour"] < META["b"]}
    for h in range(META["a"], META["lo"] + len(BARS["open"])):
        if any(0 <= h - b <= 168 for b in hours):
            x.now = h * HOUR + late
            tick(x.now)


def taken(L):
    """{(setting, perp, hour): (its share, what a dollar of it made)} of the closed trades."""
    return {(s, t["symbol"].split(":")[1][:-2], int(t["opened"] // HOUR)): (w, t["ret_pct"] / 100) for t in L["trades"] for s, w in t["settings"].items()}


def compare(L, want):
    got, hold = taken(L), {(s, sym, h): (w, v) for s, rows in want.items() for sym, h, w, v in rows}
    assert got.keys() == hold.keys() and len(got) >= 10
    for k, (w, v) in hold.items():
        assert got[k][0] == pytest.approx(w, abs=1e-5), k                      # the same share of the setting's money
        alt = '"alt"' in k[0]                                                  # setting it back to equal parts costs something here
        assert -2e-4 < v - got[k][1] < (4e-3 if alt else 2e-4), k
    assert not L["lots"] and not L["positions"] and not L["error"]
    by_hand = sum(w * v / 5 for w, v in hold.values())
    assert L["equity"] / fb.EQUITY0 - 1 == pytest.approx(by_hand, abs=0.003)


@pytest.mark.parametrize("year", ["2026", "2027"])
def test_the_reviewers_trades_come_out_again(desk, monkeypatch, year):
    """From the raw notices: the same coins in the same hours, the same shares of all five settings, the same result after costs and funding."""
    monkeypatch.setitem(uf.PICKS, "upgrade", {"2026": uf.PICKS["upgrade"][year]})
    replay(desk, uf.tick, "upgrade")
    L = bot._read(uf.UPGRADE.file, {})
    compare(L, META["want"][f"upgrade|{year}"])
    s = uf.status()
    assert s["closed"] == len(L["trades"]) and s["tier"] == "WIN" and s["halt_pct"] == 25 and s["state"] == "running"


@pytest.mark.parametrize("read_after", [6, -30])
def test_an_hour_changed_afterwards_is_not_traded(desk, read_after):
    """A notice moves its upgrade by a day. Read before the new hour it is an ordinary postponement; read after it, it is only counted as missed."""
    e = next(e for e in en.events(desk.store, "upgrade") if e["hour"] >= META["a"] and e["ven"] == "binance" and e["by"] == "review")
    n = desk.store["notices"][e["key"]]
    desk.store["notices"] = {e["key"]: n}
    day = [str(np.datetime64(int(e["t"]) + k * DAY, "s"))[:10] for k in (0, 1)]
    n["versions"].append(n["versions"][0] | {"seen": e["t"] + DAY + read_after * HOUR, "text": n["versions"][0]["text"].replace(*day)})
    late = [x for x in en.events(desk.store, "upgrade") if x["t"] > e["t"]]
    assert e["t"] + DAY in {x["t"] for x in late} and all(x["known"] == n["versions"][1]["seen"] for x in late)
    for h in (e["hour"] - 4, late[0]["hour"] + 5):                              # inside the 6 hours an entry may be late
        desk.now = h * HOUR + 30
        uf.tick(desk.now)
    L = bot._read(uf.UPGRADE.file, {})
    if read_after > 0:
        assert not L["lots"] and L["missed"] and all("after it had passed" in m["why"] for m in L["missed"])
    else:
        assert L["lots"] and not L["missed"] and all(5 <= p["late_h"] < 6 and p["event"] == late[0]["t"] for p in L["lots"])


def test_a_failed_read_changes_nothing(desk):
    e = next(e for e in en.events(desk.store, "upgrade") if e["hour"] >= META["a"] + 24)
    desk.now = e["hour"] * HOUR + 30
    uf.tick(desk.now)
    before = bot._read(uf.UPGRADE.file, {})
    assert before["lots"]
    desk.down, desk.now = True, desk.now + 200 * HOUR
    uf.tick(desk.now)
    after = bot._read(uf.UPGRADE.file, {})
    assert after["lots"] == before["lots"] and after["equity"] == before["equity"] and "OSError" in after["error"]
    desk.down, desk.gone = False, {s for v, s in COL if v == "binance"}        # an exchange that lists nothing we hold has not delisted it all ...
    full, desk.names = desk.names, lambda ven: PADS[:50]                       # ... when it lists next to nothing at all
    desk.now += 400
    uf.tick(desk.now)
    assert bot._read(uf.UPGRADE.file, {})["lots"] == before["lots"]
    desk.names, desk.gone = full, {before["lots"][0]["sym"]}                   # one coin gone among hundreds: delisted, closed at its last price
    desk.now += 400
    uf.tick(desk.now)
    assert any(t["exit"] == before["lots"][0]["price"] for t in bot._read(uf.UPGRADE.file, {})["trades"])


def test_an_empty_answer_is_asked_again(desk):
    """No bars for the coin of a due event: nothing is entered or written off, and the next try enters it, late."""
    e = next(e for e in en.events(desk.store, "upgrade") if e["hour"] >= META["a"] + 24)
    full, desk.bars = desk.bars, lambda *a: []
    desk.now = e["hour"] * HOUR + 30
    uf.tick(desk.now)
    L = bot._read(uf.UPGRADE.file, {})
    assert "no bar" in L["error"] and not L["lots"] and not L["last_event"]
    desk.bars, desk.now = full, desk.now + 400
    uf.tick(desk.now)
    L = bot._read(uf.UPGRADE.file, {})
    assert L["error"] is None and {p["coin"] for p in L["lots"]} == {e["coin"]}


def test_the_stop_rule_ends_the_book(desk):
    e = next(e for e in en.events(desk.store, "upgrade") if e["hour"] >= META["a"] + 24)
    desk.now = e["hour"] * HOUR + 30
    uf.tick(desk.now)
    L = bot._read(uf.UPGRADE.file, {})
    bot._write(uf.UPGRADE.file, L | {"peak": L["equity"] / 0.74})
    desk.now += HOUR
    uf.tick(desk.now)
    L = bot._read(uf.UPGRADE.file, {})
    assert L["killed"] and not L["lots"] and {t["why"] for t in L["trades"]} == {"stop rule"}
    assert uf.status()["state"] == "killed"


def test_the_notice_lists(monkeypatch, tmp_path):
    """The first look goes 100 days back and reads the texts a few at a time; later looks stop at the first page with a known notice.
    An empty list is an error, and nothing that was read is lost."""
    now, asked = 1_798_000_000.0, []
    monkeypatch.setattr(en, "STORE", tmp_path / "notices.json")
    monkeypatch.setattr(en, "names", lambda: META["names"])
    monkeypatch.setattr(en.time, "sleep", lambda s: None)
    monkeypatch.setattr(en, "_wait", {"until": 0.0, "why": ""})
    text = {"node": "root", "child": [{"node": "text", "text": "Fellow Binancians,"}, {"tag": "p", "child": [
        {"node": "text", "text": "The Kava (KAVA) network upgrade and hard fork will take place at approximately "}, {"node": "text", "text": "2026-12-25 14:30 (UTC)"}]}]}

    def fetch(url):
        asked.append(url)
        if "article/detail" in url:
            return json.dumps({"code": "000000", "data": {"title": "x", "publishDate": 1, "body": json.dumps(text)}})
        page = int(re.search(r"(?:page|pageNo)=(\d+)", url)[1])
        if "binance" in url:
            cat = re.search(r"catalogId=(\d+)", url)[1]
            rows = [{"code": f"{cat}-{page}-{i}", "releaseDate": (now - (page - 1) * 40 * DAY - i * 3_000) * 1000,
                     "title": "Binance Will Support the Kava (KAVA) Network Upgrade" if cat == "157" else "News"} for i in range(0 if page > 9 else 50)]
            return json.dumps({"code": "000000", "data": {"catalogs": [{"articles": rows}]}})
        return json.dumps({"retCode": 0, "result": {"list": empty or [{"url": f"https://x/{url[-60:]}{i}/", "dateTimestamp": now * 1000 - i, "title": "News"} for i in range(20)]}})

    empty = None
    monkeypatch.setattr(en, "fetch", fetch)
    S = en.refresh(now)
    assert sum("catalogId=157" in u for u in asked) == 4 and sum("article/detail" in u for u in asked) == en.READS and S["slot"] == 0
    while S["slot"] < en.slot(now):
        S = en.refresh(now)
    e = en.events(S, "upgrade")
    assert e and {x["coin"] for x in e} == {"KAVA"} and e[0]["hour"] * HOUR == 1_798_210_800 and e[0]["known"] == now  # 25 December, 15:00 UTC
    asked.clear()
    en.refresh(now + 1_800)
    assert sum("catalogId" in u for u in asked) == len(en.CATALOGS)
    monkeypatch.setattr(en, "fetch", lambda url: json.dumps({"code": "000000", "data": {"catalogs": [{"articles": []}]}}))
    with pytest.raises(RuntimeError, match="gave only 0 rows"):
        en.refresh(now + 3_600)
    assert len(json.loads(en.STORE.read_text(encoding="utf-8"))["notices"]) == len(S["notices"])

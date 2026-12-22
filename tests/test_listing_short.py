"""Listing Short 2 on paper (forwardtest/listing_short.py) against the reviewer's rebuild in round19/review_shorts."""
import copy
import json

import numpy as np
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import listing_short as ls

DAY = 86_400
T0 = 1_797_897_600.0 + 300  # 2026-12-22 00:05 UTC
M0 = int(T0 // 60)
FIX = np.load(bot.ROOT / "tests/fixtures/round19/listing_short.npz")
WANT = json.loads(str(FIX["want"]))


def daily(x, upto):
    """Hourly rows (hour, open, high, low, close, volume, funding) to daily ones, days before `upto` only."""
    d = (x[:, 0] // 24).astype(int)
    return [(int(u), x[d == u][0, 1], x[d == u][:, 2].max(), x[d == u][:, 3].min(), x[d == u][-1, 4], x[d == u][:, 5].sum())
            for u in np.unique(d[d < upto])]


@pytest.mark.parametrize("year", ["2026", "2027"])
@pytest.mark.parametrize("key", list(WANT["2026"]))
def test_the_reviewers_trades_come_out_again(key, year, monkeypatch):
    """Same days, same stop distance, same result in R, on real bars and funding, costs included."""
    x, sym, meme = FIX[key], key.split(":")[1], str(FIX[key + "|cls"]) == "meme"
    venue = "binance" if key.startswith("binance") else "bybit"
    monkeypatch.setattr(ls, "pick", lambda now: ls.PICKS[year])
    monkeypatch.setattr(ls, "memes", lambda syms: dict.fromkeys(syms, meme))
    rows, got, L = daily(x, 10**9), [], copy.deepcopy(ls.BLANK)
    at = {int(r[0]): r for r in x}
    for today in [r[0] for r in rows]:
        now, start = today * float(DAY), at.get(today * 24)
        if start is None:
            continue
        px = {venue: {sym: start[1]}}
        for p in list(L["shorts"]):
            if today - p["day"] >= ls.MAX_DAYS:
                hour = float(start[6]) * p["size"] * p["left"] * start[1] / p["entry"]  # stamped before the exit
                p["real"] += hour
                ls.close_now(L, p, px, now, "day 60")
        d = ls.signal([r for r in rows if r[0] <= today], today, ls.PICKS[year])
        if d and ls.enter(L, [(venue, sym, d)], px, now):
            got.append([today, d])
        for p in list(L["shorts"]):
            day = x[x[:, 0] // 24 == today]
            fund = {int(r[0]) * 60: r[6] for r in day if r[0] * 3600 > p["opened"]}
            closed = ls.play(p, [(int(r[0]) * 60, *r[1:5]) for r in day], fund)
            ls.mark(L, p, p["price"])
            if closed is not None:
                ls.finish(L, p, closed)
    want = WANT[year][key]
    assert want and [g[0] for g in got] == [w[0] for w in want]
    np.testing.assert_allclose([g[1] for g in got], [w[1] for w in want], rtol=1e-9)
    assert [t["r"] for t in L["trades"]] == pytest.approx([w[2] for w in want], abs=6e-4)
    assert [int(t["closed"] // DAY) for t in L["trades"]] == [w[3] for w in want]


# ── the walk through candles ──
def short(year="2026", d=0.1, **kw):
    r = ls.PICKS[year]
    return {"venue": "binance", "sym": "XUSDT", "coin": "X", "meme": False, "side": 0.0, "opened": T0, "day": int(T0 // DAY),
            "late_h": 0.08, "entry": 100.0, "d": d, "stop": 100 * (1 + d), "size": 10_000.0, "left": 1.0, "hit": False,
            "first": r["first"], "part": r["part"], "last": r["last"], "real": 0.0, "pnl": 0.0, "funding": 0.0, "cost": 0.0,
            "seen": M0, "paid": int(T0 * 1000), "price": 100.0, "fills": []} | kw


def test_a_candle_that_touches_both_is_a_stop_and_a_gap_fills_at_the_open():
    p = short()
    assert ls.play(p, [(M0, 100, 111, 75, 90)], {}) == M0
    assert p["fills"] == [{"t": M0 * 60, "price": pytest.approx(110), "share": 1.0, "why": "stop"}]
    p = short()
    ls.play(p, [(M0, 120, 125, 119, 120)], {})
    assert p["fills"][0]["price"] == 120 and p["real"] == pytest.approx(-2_000)


def test_half_comes_off_at_1r_and_the_stop_moves_from_the_next_candle():
    p = short()
    assert ls.play(p, [(M0, 100, 101, 89, 95), (M0 + 1, 95, 100, 94, 99)], {M0 + 1: 0.01}) == M0 + 1
    assert [f["why"] for f in p["fills"]] == ["first target", "break-even"]
    assert p["real"] == pytest.approx(500 + 0.01 * 5_000 * 0.95)     # the half still short received the positive rate
    p = short("2027")                                                # no first target, all of it at 3R
    assert ls.play(p, [(M0, 100, 101, 85, 95), (M0 + 1, 95, 96, 69, 70)], {}) == M0 + 1
    assert p["fills"] == [{"t": (M0 + 1) * 60, "price": pytest.approx(70), "share": 1.0, "why": "target"}]


# ── the account ──
def test_entries_share_the_room_and_a_coin_is_held_once(monkeypatch):
    monkeypatch.setattr(ls, "memes", lambda syms: {"AUSDT": False, "SOLAYERUSDT": False})
    L = copy.deepcopy(ls.BLANK) | {"shorts": [short(size=85_000.0)], "out": {"GONE": int(T0 // DAY)}}
    px = {v: dict.fromkeys(("AUSDT", "LAYERUSDT", "SOLAYERUSDT", "XUSDT", "GONEUSDT"), 100.0) for v in ("binance", "bybit")}
    found = [("binance", "XUSDT", 0.1), ("binance", "GONEUSDT", 0.1), ("binance", "AUSDT", 0.05), ("binance", "LAYERUSDT", 0.2),
             ("bybit", "SOLAYERUSDT", 0.2)]
    assert ls.enter(L, found, px, T0) == 2                           # held, closed today, and one coin on two venues
    a, b = L["shorts"][1:]
    assert (a["sym"], b["sym"]) == ("AUSDT", "LAYERUSDT")
    assert a["size"] == pytest.approx(10_000) and b["size"] == pytest.approx(5_000)   # 1% / d, at most 10% of equity
    assert a["side"] == pytest.approx(0.0015) and b["side"] == pytest.approx(0.0105)  # not known: the memecoin cost
    assert L["equity"] == pytest.approx(100_000 - 15 - 52.5)
    L["shorts"][0]["size"] = 95_000.0
    L["shorts"] = L["shorts"][:1]
    ls.enter(L, found, px, T0)
    assert sum(p["size"] for p in L["shorts"]) == pytest.approx(L["equity"], rel=1e-3)  # scaled to 100% short


@pytest.fixture
def paper(tmp_path, monkeypatch):
    """The account on made-up feeds: one signal, a flat market, and a candle feed the test can bend."""
    world = {"high": {}, "found": [("bybit", "NEWUSDT", 0.2)], "price": 100.0, "calls": 0}

    def minutes(venue, sym, start, end):
        world["calls"] += 1
        return [(m, 100.0, world["high"].get(m, 100.0), 100.0, 100.0) for m in range(start, end)]

    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(ls, "minutes", minutes)
    monkeypatch.setattr(ls, "funding", lambda *a: [])
    monkeypatch.setattr(ls, "memes", lambda syms: dict.fromkeys(syms, False))
    monkeypatch.setattr(ls, "listed", lambda: ({"binance": {"BTCUSDT": 0, "AUSDT": 0}, "bybit": {"NEWUSDT": 0}}, {}))
    monkeypatch.setattr(ls, "candidates", lambda *a: world["found"])
    monkeypatch.setattr(ls, "basket", lambda *a: ["AUSDT"])
    monkeypatch.setattr(ls, "prices", lambda: {"binance": {"BTCUSDT": 100.0, "AUSDT": 10.0}, "bybit": {"NEWUSDT": world["price"]}})
    monkeypatch.setattr(ls.fb, "prices", lambda: {"BTCUSDT": 100.0, "AUSDT": 10.0})
    monkeypatch.setattr(ls.fb, "paid", lambda held, since, now: {})
    world["book"] = lambda: bot._read(ls.FILE, {})
    return world


def test_a_stop_touched_while_the_mac_slept_is_booked_at_its_minute(paper):
    ls.tick(T0)
    L = paper["book"]()
    assert L["shorts"][0]["size"] == pytest.approx(5_000) and L["shorts"][0]["late_h"] == 0.08
    assert L["positions"]["BTCUSDT"]["weight"] == pytest.approx(0.025, rel=1e-3) == L["positions"]["AUSDT"]["weight"]
    ls.tick(T0 + 15)
    assert paper["calls"] == 0                                       # nothing is due between looks
    touched = M0 + 185
    paper["high"][touched] = 121.0
    ls.tick(T0 + 12 * 3_600)
    L = paper["book"]()
    assert L["shorts"] == [] and L["trades"][0]["closed"] == touched * 60
    assert L["trades"][0]["fills"][0]["price"] == pytest.approx(120)
    assert set(L["positions"]) == {"BTCUSDT", "AUSDT"}               # the hedge is only reset once a day
    paper["found"] = []
    ls.tick(T0 + DAY)
    L = paper["book"]()
    assert L["positions"] == {} and len(L["days"]) == 2
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - ls.fb.EQUITY0)
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - ls.fb.EQUITY0, abs=0.05)
    assert ls.status()["closed"] == 1 and ls.status()["state"] == "running"


def test_more_than_six_hours_late_is_a_missed_day(paper):
    ls.tick(T0 + 5 * 3_600)
    assert paper["book"]()["shorts"][0]["late_h"] == 5.08
    paper["found"] = [("bybit", "NEW2USDT", 0.2)]
    ls.tick(T0 + DAY + 6 * 3_600)
    assert len(paper["book"]()["shorts"]) == 1 and paper["book"]()["days"][-1]["missed"]


def test_a_failed_read_changes_nothing(paper, monkeypatch):
    ls.tick(T0)
    before = paper["book"]()

    def broken(*a):
        raise OSError("down")

    monkeypatch.setattr(ls, "minutes", broken)
    ls.tick(T0 + DAY)
    L = paper["book"]()
    assert "NEWUSDT" in L["error"] and L["next_try"] == T0 + DAY + ls.fb.RETRY
    assert {k: v for k, v in L.items() if k not in ("error", "next_try")} == {k: v for k, v in before.items()
                                                                              if k not in ("error", "next_try")}


def test_day_60_a_delisting_and_the_stop_rule(paper, monkeypatch):
    ls.tick(T0)
    paper["found"] = []
    paper["price"] = 90.0
    L = paper["book"]()
    L["shorts"][0]["day"] -= 60
    bot._write(ls.FILE, L)
    ls.tick(T0 + DAY)
    assert paper["book"]()["trades"][0]["fills"][0] == {"t": T0 + DAY, "price": 90.0, "share": 1.0, "why": "day 60"}
    L = paper["book"]() | {"shorts": [short(seen=M0 + 1440)], "peak": 200_000.0}   # XUSDT is on no list any more
    bot._write(ls.FILE, L)
    ls.tick(T0 + 2 * DAY)
    L = paper["book"]()
    assert L["trades"][-1]["fills"][0]["why"] == "delisted" and L["killed"] and L["shorts"] == [] and L["positions"] == {}
    assert ls.status()["state"] == "killed"


def test_the_version_changes_with_the_year():
    assert ls.pick(T0) == ls.PICKS["2026"] and ls.pick(T0 + 10 * DAY) == ls.PICKS["2027"] == ls.pick(T0 + 800 * DAY)

"""New-Venue Listing Fade on paper (forwardtest/venue_fade.py) against the reviewer's rebuild in round19/review_events."""
import json

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import venue_fade as vf

DAY, HOUR = 86_400, 3_600
FIX = np.load(bot.ROOT / "tests/fixtures/round19/venue_fade.npz")
META = json.loads(str(FIX["meta"]))
T0 = 1_797_897_600  # 2026-12-22 00:00 UTC


@pytest.fixture
def paper(tmp_path, monkeypatch):
    """The account on made-up feeds the test can bend: prices, a coin's 1-minute highs, funding, and the venues' lists."""
    w = {"px": {"NEWUSDT": 10.0, "AUSDT": 5.0, "BUSDT": 2.0} | {f"H{i}USDT": 1.0 for i in range(10)}, "bars": lambda s, a, b: [
        (m, 10.0, 10.0, 10.0, 10.0) for m in range(a, b)], "funding": lambda s, a, b: [], "qv": 2e6, "age": 100,
        "lists": {v: {"OLD": "KRW-OLD"} for v in vf.WAIT}, "first": {}, "krw": 1_400.0, "calls": []}

    def candles(venue, market, count=200):
        w["calls"].append(market)
        if market == "KRW-USDT":
            return [(0, w["krw"])]
        c = market[4:]
        usd = w["px"].get(f"{c}USDT", w["px"].get(f"1000{c}USDT", 0) / 1000) * w.get("off", 1.0)
        return [(d, usd * w["krw"]) for d in w["first"].get(c, [])]

    def listed(venue):
        if w.get("down") == venue:
            raise OSError("down")
        return w["lists"][venue]

    monkeypatch.setitem(vf.BLANK, "known", {v: ["OLD"] for v in vf.WAIT})
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(vf, "listed", listed)
    monkeypatch.setattr(vf, "candles", candles)
    monkeypatch.setattr(vf, "dollars", lambda v, m: candles(v, m)[-1][1] / w["krw"])
    monkeypatch.setattr(vf, "perps", lambda: {s: (w["now"] - w["age"] * DAY) * 1000 for s in w["px"]})
    monkeypatch.setattr(vf.cr, "ranks", lambda m: ["-"] * 40 + w.get("names", [f"H{i}USDT" for i in range(10)]))
    monkeypatch.setattr(vf.fb, "prices", lambda: w["px"])
    monkeypatch.setattr(vf.fb, "_klines", lambda s, n: [[(w["now"] // DAY - d) * DAY * 1000, *[1] * 6, w["qv"]] for d in (3, 2, 1, 0)])
    monkeypatch.setattr(vf.fb, "paid", lambda held, since, now: w.get("paid", lambda *a: {})(held, since, now))
    monkeypatch.setattr(vf.ls, "minutes", lambda v, s, a, b: w["bars"](s, a, b))
    monkeypatch.setattr(vf.ls, "funding", lambda v, s, a, b: w["funding"](s, a, b))

    def at(now):
        w["now"] = now
        vf.tick(now)
        return bot._read(vf.FILE, {})

    def new(coin, venue="upbit", day=T0 // DAY - 1):
        w["lists"][venue] = w["lists"][venue] | {coin: f"KRW-{coin}"}
        w["first"][coin] = [day]

    w["at"], w["new"] = at, new
    return w


@pytest.mark.parametrize("m", META, ids=lambda m: m["key"])
def test_the_reviewers_trades_come_out_again(paper, m, monkeypatch):
    """Found on the venue's list, shorted the right morning, and the same result after costs and funding, on real bars.
    The review's flat hedge funding is taken out, and so is the funding stamp of the hour after a stop."""
    coin, basket = FIX[m["key"] + "|coin"].T.astype(float), FIX[m["key"] + "|hedge"].astype(float)
    start = int(pd.Timestamp(m["day"], tz="UTC").timestamp())
    h0 = start // HOUR
    rule = {"venues": [m["venue"]], "hold": m["hold"], "stop": 0.3}
    assert m["hold"] in {p["hold"] for p in (vf.PICKS["2026"], vf.PICKS["2027"])}
    monkeypatch.setattr(vf, "pick", lambda now: rule)

    def bars(s, a, b):  # an hourly bar as two candles: its first price on the hour, the rest half an hour later
        out = []
        for h in range(a // 60, b // 60 + 1):
            o, hi, cl, _ = coin[min(h - h0, len(coin) - 1)]
            out += [x for x in ((h * 60, o, o, o, o), (h * 60 + 30, o, hi, o, cl)) if a <= x[0] < b]
        return out

    paper["bars"] = bars
    paper["funding"] = lambda s, a, b: [(int((h0 + k) * HOUR * 1000), coin[k, 3]) for k in range(len(coin))
                                        if coin[k, 3] and a <= (h0 + k) * HOUR * 1000 <= b]
    paper["names"], paper["qv"], paper["px"] = m["names"], m["qv"] / 3, {}
    paper["new"](vf.coin(m["sym"])[0], m["venue"], start // DAY - vf.WAIT[m["venue"]])

    def prices(k):
        paper["px"] = {m["sym"]: coin[k, 0]} | {s: x for s, x in zip(m["names"], basket[k], strict=True) if np.isfinite(x)}
    for k in range(m["hours"] + 1):
        prices(k)
        L = paper["at"](start + k * HOUR + 200)
        if k < m["hours"]:
            assert [p["sym"] for p in L["shorts"]] == [m["sym"]], L["log"]
    assert L["shorts"] == [] and L["positions"] == {} and len(L["trades"]) == 1
    assert (L["trades"][0]["fills"][-1]["why"] == "stop") == m["stopped"]
    assert (L["equity"] - 100_000) / 10_000 == pytest.approx(m["want"], abs=3e-4)
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.2)


def test_the_first_run_takes_no_known_coin_for_new(paper, monkeypatch):
    monkeypatch.setitem(vf.BLANK, "known", {v: vf.SEED[v] for v in vf.WAIT})
    paper["lists"] = {v: {c: f"KRW-{c}" for c in vf.SEED[v]} for v in vf.WAIT}
    assert min(len(x) for x in paper["lists"].values()) > 300
    L = paper["at"](T0 + 200)
    assert L["shorts"] == [] and L["events"] == [] and L["log"] == [] and paper["calls"] == []
    assert vf.status()["state"] == "running" and vf.status()["tier"] == "MOONSHOT"


def test_a_new_coin_is_shorted_with_its_hedge_and_bithumb_waits_a_day(paper):
    paper["new"]("NEW")
    paper["new"]("A", "bithumb")
    L = paper["at"](T0 + 200)
    assert [(p["sym"], p["size"], p["stop"], p["until"]) for p in L["shorts"]] == [("NEWUSDT", 10_000.0, 13.0, T0 // DAY + 14)]
    assert sum(p["qty"] * p["price"] for p in L["positions"].values()) == pytest.approx(10_000)
    assert L["equity"] == pytest.approx(100_000 - 15 - 10) and [e["coin"] for e in L["events"]] == ["A"]
    calls = len(paper["calls"])
    assert paper["at"](T0 + 230) == L and len(paper["calls"]) == calls     # nothing is due between looks
    L = paper["at"](T0 + DAY + 200)
    assert [p["sym"] for p in L["shorts"]] == ["NEWUSDT", "AUSDT"] and L["days"][-1]["shorts"] == 2
    paper["bars"] = lambda s, a, b: [(i, *((10.0, 13.5, 5.0, 10.0) if s == "NEWUSDT" else (5.0,) * 4)) for i in range(a, b)]
    L = paper["at"](T0 + DAY + 600)
    t = L["trades"][0]
    assert t["symbol"] == "BINANCE:NEWUSDT.P" and t["pnl"] == pytest.approx(-3_000 - 130 - 15 - 19.5)
    assert sum(p["qty"] * p["price"] for p in L["positions"].values()) == pytest.approx(L["shorts"][0]["size"])


@pytest.mark.parametrize("bend, why", [
    ({"off": 1.5}, "does not single out"), ({"qv": 0.9e6}, "traded only"), ({"age": 20}, "under 21 days"),
    ({"px": {"XUSDT": 1.0}}, "no Binance perp")])
def test_in_doubt_the_coin_is_skipped_and_the_reason_kept(paper, bend, why):
    paper["new"]("NEW")
    paper.update(bend)
    L = paper["at"](T0 + 200)
    assert L["shorts"] == [] and why in L["log"][-1]["what"] and L["events"] == [] and L["missed"] == 0


def test_a_late_morning_is_missed_and_an_old_name_is_no_event(paper):
    paper["at"](T0 - DAY + 200)
    paper["new"]("NEW")
    paper["new"]("A", day=T0 // DAY - 300)          # a renamed market: its candles are old
    paper["lists"]["upbit"]["B"] = "KRW-B"          # listed, not trading yet
    L = paper["at"](T0 + 13 * HOUR)
    assert L["shorts"] == [] and L["missed"] == 1 and "B" not in L["known"]["upbit"] and "A" in L["known"]["upbit"]
    paper["first"]["B"] = [T0 // DAY]
    assert [p["sym"] for p in paper["at"](T0 + DAY + 200)["shorts"]] == ["BUSDT"]


def test_the_hedges_funding_is_booked_once(paper):
    paper["new"]("NEW")
    paper["at"](T0 + 200)
    asked = []

    def paid(held, since, now):
        asked.append((since, now))
        return {s: [{"fundingTime": (T0 + h * HOUR) * 1000, "fundingRate": 1e-4, "markPrice": 1.0} for h in (0, 8, 16, 24)] for s in held}

    paper["paid"] = paid
    L = paper["at"](T0 + DAY + 200)
    assert asked == [(T0 + 200, T0 + DAY + 200)] and L["last"] == T0 + DAY + 200
    assert L["days"][-1]["funding"] == pytest.approx(-3.0)          # three stamps on 10,000 long; the one before the entry is not paid


def test_a_venue_that_is_down_does_not_stop_the_others(paper):
    paper["new"]("NEW")
    paper["down"] = "coinbase"
    L = paper["at"](T0 + 200)
    assert len(L["shorts"]) == 1 and "coinbase" in L["error"] and "coinbase" not in L["scanned"]
    paper["down"] = None
    L = paper["at"](T0 + 200 + vf.fb.RETRY)
    assert L["error"] is None and set(L["scanned"]) == set(vf.WAIT) and len(L["shorts"]) == 1


def test_the_version_changes_with_the_year():
    assert vf.pick(T0) == vf.PICKS["2026"] and vf.pick(T0 + 10 * DAY) == vf.PICKS["2027"] == vf.pick(T0 + 800 * DAY)


# ── the sale at 00:00:05 (round 22) ──
EVE = T0 - 590                                      # 23:50:10 UTC


@pytest.fixture
def night(paper, monkeypatch):
    """An evening look, the prices of 00:00:05 and the loop that comes later. `falls` is what NEW does in those minutes."""
    monkeypatch.setattr(vf, "OPEN", {})
    armed = []
    monkeypatch.setattr(vf, "arm", armed.append)

    def midnight(day=T0 // DAY):
        vf.OPEN[day] = (day * DAY + 5.4, dict(paper["px"]))

    paper["armed"], paper["midnight"] = armed, midnight
    return paper


def test_the_coin_is_chosen_at_2350_and_sold_at_the_price_of_midnight(night):
    night["at"](EVE - DAY)
    night["new"]("NEW")
    L = night["at"](EVE)
    assert L["shorts"] == [] and night["armed"] == [T0 // DAY - 1, T0 // DAY]
    assert [(e["sym"], e["day"], e["planned"]) for e in L["events"]] == [("NEWUSDT", T0 // DAY, EVE)]
    calls = len(night["calls"])
    night["midnight"]()
    night["px"] = night["px"] | {"NEWUSDT": 9.0, "H3USDT": 2.0}         # 10% lower when the loop gets here, 21 minutes later
    L = night["at"](T0 + 1_260)
    p = L["shorts"][0]
    assert (p["entry"], p["opened"], p["late_h"], p["until"]) == (10.0, T0 + 5.4, 0.0, T0 // DAY + 14) and len(night["calls"]) == calls
    assert L["positions"]["H3USDT"]["price"] == 1.0 and L["equity"] == pytest.approx(100_000 - 25) and L["events"] == []
    night["bars"] = lambda s, a, b: [(m, 9.0, 9.0, 9.0, 9.0) for m in range(a, b)]
    L = night["at"](T0 + 1_290)                                         # and the next look has both at the price of now
    assert L["shorts"][0]["price"] == 9.0 and L["equity"] == pytest.approx(100_000 - 25 + 1_000 + 1_000)


def test_a_mac_that_slept_through_midnight_sells_late_at_the_price_of_now(night):
    night["at"](EVE - DAY)
    night["new"]("NEW")
    night["at"](EVE)
    night["px"] = night["px"] | {"NEWUSDT": 9.0}
    p = night["at"](T0 + 3 * HOUR)["shorts"][0]
    assert (p["entry"], p["opened"], p["late_h"]) == (9.0, T0 + 3 * HOUR, 3.0)
    night["new"]("A", day=T0 // DAY)
    night["at"](EVE + DAY)
    L = night["at"](T0 + DAY + 13 * HOUR)
    assert len(L["shorts"]) == 1 and L["missed"] == 1 and "missed" in L["log"][-1]["what"]


def test_a_coin_found_after_midnight_never_gets_the_price_of_midnight(night):
    night["at"](EVE - DAY)
    night["down"] = "upbit"
    L = night["at"](EVE)
    assert "upbit" in L["error"] and L["next_scan"] == EVE + 60         # asked again before midnight
    night["midnight"]()
    night["down"] = None
    night["new"]("NEW")
    night["px"] = night["px"] | {"NEWUSDT": 9.0}
    p = night["at"](T0 + 1_260)["shorts"][0]
    assert (p["entry"], p["opened"]) == (9.0, T0 + 1_260)


def test_one_coin_that_cannot_be_read_does_not_hold_up_the_others(night, monkeypatch):
    night["at"](EVE - DAY)
    night["new"]("NEW")
    night["new"]("A")
    klines = vf.fb._klines
    monkeypatch.setattr(vf.fb, "_klines", lambda s, n: [] if s == "AUSDT" else klines(s, n))
    L = night["at"](EVE)
    assert ["sym" in e for e in L["events"]] == [False, True] and L["error"] == "not read: A"
    monkeypatch.setattr(vf.fb, "_klines", klines)
    assert all("sym" in e for e in night["at"](EVE + 60)["events"])


def test_a_ledger_from_before_the_repair_loads_and_its_short_is_closed_at_midnight(night):
    """A short opened by the old code six minutes late, with no event waiting and the venues last looked at that morning."""
    day = T0 // DAY - 14
    old = {"venue": "binance", "sym": "NEWUSDT", "coin": "NEW", "listed_on": "upbit", "meme": False, "side": 0.0015, "opened": day * DAY + 381.6,
           "day": day, "until": day + 14, "late_h": 0.11, "entry": 12.0, "d": 0.3, "stop": 15.6, "size": 10_000.0, "left": 1.0, "hit": False,
           "first": None, "part": 0.0, "last": 99.0, "real": -15.0, "pnl": 10_000 / 6 - 15, "funding": 0.0, "cost": 15.0,
           "seen": T0 // 60 - 20, "paid": (T0 - 600) * 1000, "price": 10.0, "fills": [], "hedge": {f"H{i}USDT": [1_000.0, 1.0] for i in range(10)}}
    L = {"since": day * DAY - 5e4, "equity": 101_641.67, "peak": 102_000.0, "last": day * DAY + 381.6, "killed": None, "next_try": 0.0, "error": None,
         "positions": {f"H{i}USDT": {"qty": 1_000.0, "price": 1.0, "weight": 0.01} for i in range(10)}, "coins": {"NEWUSDT": 1_651.67}, "days": [],
         "out": {}, "next_look": 0.0, "funding": 0.0, "cost": 0.0, "shorts": [old], "trades": [], "daily": T0 // DAY - 1,
         "scanned": dict.fromkeys(vf.WAIT, T0 // DAY - 1), "next_scan": 0.0, "known": {v: ["OLD"] for v in vf.WAIT}, "events": [], "log": [], "missed": 0}
    bot._write(vf.FILE, L)
    got = night["at"](EVE)
    p = got["shorts"][0]
    assert p | {"pnl": 0} == old | {"pnl": 0, "seen": (EVE - 120) // 60} and p["pnl"] == pytest.approx(old["pnl"])
    assert got["scanned"] == dict.fromkeys(vf.WAIT, T0 // DAY) and got["error"] is None
    night["midnight"]()
    night["px"] = night["px"] | {"NEWUSDT": 11.0}
    got = night["at"](T0 + 1_260)
    t = got["trades"][0]
    assert got["shorts"] == [] and got["positions"] == {} and t["fills"][-1] == {"t": T0 + 5.4, "price": 10.0, "share": 1.0, "why": "time"}
    assert got["equity"] == pytest.approx(101_641.67 - 12.5 - 10) and vf.status()["closed"] == 1


def test_the_stop_rule_never_sells_at_the_price_of_midnight(night):
    night["at"](EVE - DAY)
    night["new"]("NEW")
    night["midnight"](T0 // DAY - 1)
    night["at"](EVE)
    night["midnight"]()
    night["at"](T0 + 1_260)
    bot._write(vf.FILE, bot._read(vf.FILE, {}) | {"peak": 200_000.0})
    night["at"](EVE + DAY)
    L = bot._read(vf.FILE, {})
    assert L["killed"] == EVE + DAY and L["shorts"] == [] and L["positions"] == {}
    bot._write(vf.FILE, L | {"killed": None})
    night["midnight"](T0 // DAY + 1)
    assert night["at"](T0 + DAY + 1_260)["killed"] is None           # looked at with the prices of 00:00:05: nothing is decided on them


def test_the_thread_reads_the_prices_five_seconds_after_midnight(monkeypatch):
    clock, naps = [T0 - 12.0], []

    def wait(s):
        naps.append(s)
        clock[0] += s

    answers = [OSError("down"), {"NEWUSDT": 10.0}]
    monkeypatch.setattr(vf, "OPEN", {T0 // DAY: None})
    monkeypatch.setattr(vf.fb, "prices", lambda: x if isinstance(x := answers.pop(0), dict) else (_ for _ in ()).throw(x))
    vf.watch(T0 // DAY, lambda: clock[0], wait)
    assert vf.OPEN == {T0 // DAY: (T0 + 7.0, {"NEWUSDT": 10.0})} and naps == [5.0, 5.0, 5.0, 2.0, 2.0]
    assert vf.opened(T0 + 1_260) == vf.OPEN[T0 // DAY] and vf.opened(T0 + 3 * HOUR) is None and vf.opened(T0 + DAY + 300) is None
    monkeypatch.setattr(vf, "OPEN", {})
    vf.watch(T0 // DAY, lambda: T0 + 1_800.0, wait)                     # the Mac woke up half an hour later: no prices, nothing is asked
    assert vf.OPEN == {}

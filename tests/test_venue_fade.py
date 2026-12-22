"""New-Venue Listing Fade on paper (forwardtest/venue_fade.py) against the reviewer's rebuild in round19/review_events."""
import json

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import venue_fade as vf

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
    monkeypatch.setattr(vf.fb, "_klines", lambda s, n: [[(w["now"] // DAY - d) * DAY * 1000, *[0] * 6, w["qv"]] for d in (3, 2, 1, 0)])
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

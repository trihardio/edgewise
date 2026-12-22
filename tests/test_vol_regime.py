"""Volatility regime options on paper (forwardtest/vol_regime.py) against the reviewer's rebuild in round19/review_options."""
import copy
import gzip
import json
import math
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist

import pytest

from edgewise.forwardtest import bot, options
from edgewise.forwardtest import vol_regime as v

HOUR, DAY = 3600, 86_400
FRI = date(2026, 12, 25)
NOON = datetime(2026, 12, 25, 12, tzinfo=UTC).timestamp()
FIX = json.loads(gzip.decompress((bot.ROOT / "tests/fixtures/round19/vol_regime.json.gz").read_bytes()))


def option(name, bid, ask, iv=60.0, forward=50_000.0, mark=None):
    _, day, strike, kind = name.split("-")
    return {"name": name, "expiry": datetime.strptime(day, "%d%b%y").replace(hour=8, tzinfo=UTC).timestamp(), "strike": float(strike),
            "call": kind == "C", "iv": iv, "forward": forward, "bid": bid, "ask": ask, "mark": mark or (bid + ask) / 2}


def account(equity=100_000.0):
    return copy.deepcopy(v.BLANK) | {"equity": equity, "peak": equity}


# ── parity ──
def price(f, k, years, iv, call):
    """Black-76, as a share of the forward: the reviewer's `black`."""
    root = iv / 100 * years**0.5
    d1 = math.log(f / k) / root + root / 2
    c = NormalDist().cdf(d1) - k / f * NormalDist().cdf(d1 - root)
    return c if call else c - 1 + k / f


def sheet(w, now):
    """The reviewer's smile turned into quotes: his model price, less and plus his half-spread."""
    out = []
    for e, book in w["chain"].items():
        e = float(e)
        days, years = (e - now) / DAY, (e - now) / (365 * DAY)
        f, strikes, ivs = book or (1.0, [1.0], [0.5])  # an expiry he did not choose must not be chosen here either
        for k, iv in zip(strikes, ivs, strict=True):
            for call in (True, False):
                d, m = abs(options.delta(f, k, iv * 100, years, call)), price(f, k, years, iv * 100, call)
                half = 5.0 if d > 0.28 else 4.5 if d > 0.15 else 2.0 if days <= 9 else 3.0 if days <= 32 else 5.0
                half = min(half * 1e-4 * w["spread"], 0.5 * max(m, 1e-4))
                out.append({"name": f"{e}-{k}-{call}", "expiry": e, "strike": k, "call": call, "iv": iv * 100, "forward": f,
                            "bid": m - half, "ask": m + half, "mark": m})
    return out


@pytest.mark.parametrize("w", FIX, ids=lambda w: f"{w['coin']} {w['friday']}")
def test_the_reviewers_structures_come_out_again(w, monkeypatch):
    """Same p, expiries, strikes, sizes and, settled at the real delivery price, the same profit."""
    monkeypatch.setattr(v, "pick", lambda d: v.PICKS["2026"])  # all 13 structures
    friday = date.fromisoformat(w["friday"])
    now, n = v.at(friday, v.OPEN), len(w["dvol"])
    assert v.place({friday - timedelta(days=n - 1 - i): x for i, x in enumerate(w["dvol"])}, friday) == pytest.approx(w["p"])
    for p, side in ((0.0, "long"), (1.0, "short")):  # each leg at full weight, so that every structure is compared
        L = account(1e9)
        v.enter(L, w["coin"], p, w["index"], sheet(w, now), friday, now, 1e9)
        want = [x for x in w["want"] if (x["kind"] in ("straddle", "strangle")) == (side == "long")]
        assert {(x["kind"], x["days"]) for x in L["book"]} == {(x["kind"], x["days"]) for x in want}
        for x in want:
            got = next(g for g in L["book"] if (g["kind"], g["days"]) == (x["kind"], x["days"]))
            assert got["expiry"] == x["expiry"] and got["side"] == side
            assert [[q["call"], q["strike"], q["sign"]] for q in got["legs"]] == x["legs"]
            size = got["qty"] * w["index"]
            assert size == pytest.approx(1e9 * 0.5 * 7 / x["days"] / (7 if side == "long" else 6), rel=1e-3)
            v.settle(L, got, x["delivery"])
            assert got["pnl"] / size == pytest.approx(x["pnl"], abs=1e-4)


# ── the money, worked by hand: 1 BTC at an index of 50,000 ──
@pytest.fixture
def one(monkeypatch):
    def go(side, kind, p, rows):
        monkeypatch.setattr(v, "pick", lambda d: {side: [[kind, 7]]})
        L = account()
        done = v.enter(L, "BTC", p, 50_000.0, rows, FRI, NOON, L["equity"])
        return L, done
    return go


def test_a_bought_straddle(one):
    L, _ = one("buy", "straddle", 0.0, [option("BTC-1JAN27-50000-C", 0.029, 0.030), option("BTC-1JAN27-50000-P", 0.027, 0.028)])
    p = L["book"][0]
    assert (p["qty"], p["paid"], p["fees"], p["held"]) == pytest.approx((1.0, 2_900, 30, 0))  # 0.058 BTC, 2 x 0.0003 BTC
    assert p["value"] == pytest.approx(2_850) and L["equity"] == pytest.approx(100_000 - 50 - 30)  # worth its mark
    assert v.cash(L) == pytest.approx(100_000 - 2_930) and L["cost"] == pytest.approx(80)
    v.settle(L, p, 56_000.0)          # the call pays 6,000 / 56,000 BTC = 6,000 dollars, less 1.5 bp of 56,000
    assert L["equity"] == pytest.approx(100_000 - 2_930 + 6_000 - 8.4) == pytest.approx(v.cash(L))
    assert L["book"] == [] and L["trades"][0]["pnl"] == pytest.approx(3_061.6)


@pytest.mark.parametrize("delivery, pays, fee", [(51_000, 0, 0), (45_000, 3_000, 6.75), (40_000, 4_000, 12)])
def test_a_sold_put_spread_never_loses_more_than_is_set_aside(one, delivery, pays, fee):
    L, _ = one("sell", "put spread", 1.0, [option("BTC-1JAN27-48000-P", 0.012, 0.013), option("BTC-1JAN27-44000-P", 0.003, 0.004)])
    p = L["book"][0]
    assert (p["qty"], p["paid"], p["fees"], p["held"]) == pytest.approx((1.0, -400, 30, 4_000))  # sold at 0.012, bought at 0.004
    assert p["value"] == pytest.approx(-450) and L["equity"] == pytest.approx(100_000 - 50 - 30)
    assert v.cash(L) == pytest.approx(100_000 + 400 - 30 - 4_000)
    v.settle(L, p, float(delivery))
    assert L["equity"] == pytest.approx(100_000 + 400 - 30 - pays - fee)


@pytest.mark.parametrize("bid, ask, why", [(None, 0.028, "no quote"), (0.0, 0.028, "no quote"), (0.022, 0.028, "too wide")])
def test_one_bad_leg_skips_the_whole_structure(one, bid, ask, why):
    bad = option("BTC-1JAN27-50000-P", bid, ask, mark=0.026)
    L, done = one("buy", "straddle", 0.0, [option("BTC-1JAN27-50000-C", 0.029, 0.030), bad])
    assert L["book"] == [] and L["equity"] == 100_000 and why in done["skipped"][0]


def test_no_cash_no_trade(one):
    rows = [option("BTC-1JAN27-48000-P", 0.012, 0.013), option("BTC-1JAN27-44000-P", 0.003, 0.004)]
    L, _ = one("sell", "put spread", 1.0, rows)
    L["book"][0]["held"] = 98_000
    assert "cash" in v.enter(L, "BTC", 1.0, 50_000.0, rows, FRI, NOON, 100_000)["skipped"][0]


# ── the real tick on a made-up Deribit ──
@pytest.fixture
def paper(tmp_path, monkeypatch):
    world = {"calls": 0, "index": {"BTC": 50_000.0, "ETH": 2_000.0}, "old": 0, "delivery": True, "now": 0.0}

    def api(method, **k):
        world["calls"] += 1
        now = world["now"]
        if method == "get_volatility_index_data":  # at its yearly high today: only sells
            end = int(now // DAY) * DAY + 7 * HOUR
            return {"data": [[(end - i * DAY) * 1000, 0, 0, 0, 90.0 - i / 10] for i in range(366)][::-1], "continuation": None}
        if method == "get_delivery_prices":
            coin = k["index_name"][:3].upper()
            days = [datetime.fromtimestamp(now - i * DAY, UTC).date().isoformat() for i in range(30)]
            return {"data": [{"date": d, "delivery_price": world["index"][coin]} for d in days] if world["delivery"] else []}
        s, out = world["index"][k["currency"]], []
        for i in range(43):
            e = datetime.fromtimestamp(now + i * DAY, UTC).replace(hour=8, minute=0, second=0)
            years = (e.timestamp() - now) / (365 * DAY)
            for m in range(60, 141, 2) if e.weekday() == 4 and years > 0 else ():
                for c in "CP":
                    x = price(s, s * m / 100, years, 60.0, c == "C")
                    out.append({"instrument_name": f"{k['currency']}-{e.day}{e:%b%y}-{s * m / 100:.0f}-{c}".upper(), "mark_iv": 60.0,
                                "underlying_price": s, "estimated_delivery_price": s, "mark_price": x,
                                "bid_price": max(x - 3e-4, x * 0.8), "ask_price": min(x + 3e-4, x * 1.2),
                                "creation_timestamp": (now - world["old"]) * 1000})
        return out

    def go(now):
        world["now"] = now
        v.tick(now)
        return bot._read(v.FILE, {})

    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(options, "_api", api)
    return world, go


def test_a_week_from_entry_to_expiry_and_a_missed_friday(paper):
    world, go = paper
    assert go(NOON - 27 * HOUR)["days"][0]["equity"] == 100_000 and world["calls"] == 0  # Thursday: nothing held, no network
    go(NOON - 1)
    calls = world["calls"]
    L = go(NOON + 60)
    assert calls == 0 and L["weeks"][0]["day"] == "2026-12-25" and L["weeks"][0]["BTC"]["p"] == 1.0
    assert {p["side"] for p in L["book"]} == {"short"} and {p["coin"] for p in L["book"]} == {"BTC", "ETH"}
    assert L["equity"] < 100_000 and L["error"] is None
    calls = world["calls"]
    assert go(NOON + 3 * HOUR) == L and world["calls"] == calls          # once a Friday
    s = v.status()
    assert s["tier"] == "MOONSHOT" and s["halt_pct"] == 25 and len(s["positions"]) == len(L["book"]) and s["state"] == "running"
    week = [p for p in L["book"] if p["days"] == 7]
    L = go(NOON + 6 * DAY + 20 * HOUR + 400)                              # Friday 08:06: the 7-day ones have settled
    assert len(L["trades"]) == len(week) and all(t["price"] == world["index"][t["coin"]] for t in L["trades"])
    assert len(L["days"]) == 3 and L["days"][-1]["equity"] == pytest.approx(L["equity"], abs=0.01)
    L = go(NOON + 7 * DAY + 9 * HOUR)                                     # 21:00: asleep all afternoon
    assert L["weeks"][-1] == {"day": "2027-01-01", "missed": True} and v.status()["missed_weeks"] == 1


def test_late_data_changes_nothing_and_is_tried_again(paper):
    world, go = paper
    L = go(NOON)
    held, world["delivery"] = L["book"], False
    t = NOON + 6 * DAY + 20 * HOUR + 400
    L = go(t)
    assert "delivery price" in L["error"] and L["book"] == held and L["trades"] == []
    world["delivery"], world["old"] = True, 3_600
    L = go(t + 901)
    assert "old" in L["error"] and L["book"] == held
    world["old"] = 0
    L = go(t + 1_900)
    assert L["error"] is None and L["trades"]


def test_the_stop_rule_closes_at_the_quotes_and_stays_closed(paper):
    world, go = paper
    L = go(NOON)
    bot._write(v.FILE, L | {"peak": L["equity"] / 0.74})
    L = go(NOON + DAY)
    assert L["killed"] and L["book"] == [] and {t["why"] for t in L["trades"]} == {"stop rule"}
    calls = world["calls"]
    assert go(NOON + 7 * DAY) == L and world["calls"] == calls

"""V36 on paper (forwardtest/options.py, D-188): the Friday iron condor on BTC and ETH, from PAPER_SPEC.md of round 14 W3.
Offline: a fake Deribit, a temp bot folder, and never the live ledger."""

from __future__ import annotations

import hashlib
import math
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from statistics import NormalDist

import pytest

from lemma.forwardtest import bot, broker, options

FRI = datetime(2026, 12, 18, tzinfo=UTC)          # a Friday
NEXT = FRI + timedelta(days=7)                    # its expiry week: Friday 2026-12-25
LIVE = bot.ROOT / "data" / "portfolio" / "forward-bot" / "options.json"


def at(day: datetime, h: int, m: int = 0) -> float:
    return day.replace(hour=h, minute=m).timestamp()


def b76(f, k, s, t, call):
    d1 = (math.log(f / k) + 0.5 * s * s * t) / (s * math.sqrt(t))
    n = NormalDist().cdf
    return f * n(d1) - k * n(d1 - s * math.sqrt(t)) if call else k * n(-(d1 - s * math.sqrt(t))) - f * n(-d1)


def chain(now: float, expiry=NEXT, index=90_000.0, iv=60.0, strikes=range(50_000, 130_001, 1_000), coin="BTC"):
    """A Deribit book summary: one expiry, Black-76 marks, bid/ask 3% either side."""
    t = (expiry.replace(hour=8) .timestamp() - now) / (365 * 86400)
    tag = f"{expiry.day}{expiry.strftime('%b%y').upper()}"  # Deribit writes 4DEC26 and 18DEC26
    rows = []
    for k in strikes:
        for c in "CP":
            m = b76(index, k, iv / 100, t, c == "C") / index
            rows.append({"instrument_name": f"{coin}-{tag}-{k}-{c}", "mark_price": round(m, 6), "mark_iv": iv,
                         "underlying_price": index, "bid_price": round(m * 0.97, 6), "ask_price": round(m * 1.03, 6),
                         "estimated_delivery_price": index})
    return rows


class Deribit:
    """The three public calls the job makes, with Deribit's paging: the newest 1,000 hourly rows and a `continuation`."""

    def __init__(self, today=None, days=365, value=50.0, today_value=50.0):
        today = today or FRI.date()
        self.dv = {today - timedelta(days=i): value for i in range(1, days + 1)} | {today: today_value}
        self.books, self.delivery, self.calls = {}, {}, []

    def __call__(self, method, **p):
        self.calls.append(method)
        if method == "get_volatility_index_data":
            lo, hi = p["start_timestamp"], p["end_timestamp"]
            rows = sorted((datetime(d.year, d.month, d.day, h, tzinfo=UTC).timestamp() * 1000, v if h == 7 else 999.0)
                          for d, v in self.dv.items() for h in range(24))
            rows = [[int(t), 1, 1, 1, v] for t, v in rows if lo <= t <= hi]
            page = rows[-1000:]
            return {"data": page, "continuation": rows[-1001][0] if len(rows) > 1000 else None}
        if method == "get_book_summary_by_currency":
            return self.books[p["currency"]]
        if method == "get_delivery_prices":  # as Deribit: newest first, at most 100 rows a call
            rows = sorted(self.delivery.get(p["index_name"], []), reverse=True)
            start = p["offset"]
            return {"data": [{"date": d, "delivery_price": v} for d, v in rows[start:start + min(p["count"], 100)]]}
        raise AssertionError(method)


@pytest.fixture(autouse=True)
def world(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "LEDGER", tmp_path / "paper.json")
    monkeypatch.setattr(broker, "STORE", tmp_path / "paper.json")
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(options, "_regime", lambda day: "bear")
    api = Deribit()
    monkeypatch.setattr(options, "_api", api)
    bot.save_settings(running=True, now=0.0)
    return api


# ── F2: DVOL at 08:00 against its own 365-day median ──────────
def test_f2_is_at_or_above_the_median_and_needs_90_days():
    d = FRI.date()
    hist = {d - timedelta(days=i): 50.0 for i in range(1, 366)}
    assert options.f2(hist | {d: 50.0}, d) == (True, 50.0, 50.0, 365)          # equal to the median counts
    assert options.f2(hist | {d: 49.9}, d)[0] is False
    old = {d - timedelta(days=i): 80.0 for i in range(366, 400)}                # older than 365 days: not history
    assert options.f2(hist | old | {d: 49.9}, d)[3] == 365
    short = lambda n: {d - timedelta(days=i): 50.0 for i in range(1, n + 1)} | {d: 90.0}
    assert options.f2(short(89), d)[0] is False and options.f2(short(90), d)[0] is True
    assert options.f2(hist, d)[0] is False                                       # no value for today


def test_dvol_reader_takes_the_close_of_the_candle_that_opens_at_0700(world):
    now = at(FRI, 8, 6)
    world.dv[FRI.date() - timedelta(days=1)] = 77.0
    got = options.dvol08("BTC", now)
    assert got[FRI.date()] == 50.0 and got[FRI.date() - timedelta(days=1)] == 77.0 and 999.0 not in got.values()
    assert world.calls.count("get_volatility_index_data") > 8                    # 8,700 hourly rows, 1,000 a page


# ── strikes ──────────────────────────────────────────────────
def pick(now=None, **kw):
    now = at(FRI, 8, 6) if now is None else now
    return options.legs_for(chain(now, **kw), "BTC", NEXT.replace(hour=8), now)


def test_strikes_are_the_nearest_delta_and_the_wings_lie_strictly_outside():
    now = at(FRI, 8, 6)
    sp, wp, sc, wc = pick(now)
    assert (sp["strike"], wp["strike"], sc["strike"]) == (86_000, 81_000, 94_000)   # worked by hand: 0.278, 0.096, 0.315
    assert [x["kind"] for x in (sp, wp, sc, wc)] == ["short_put", "wing_put", "short_call", "wing_call"]
    assert [x["sign"] for x in (sp, wp, sc, wc)] == [-1, 1, -1, 1]
    t = (NEXT.replace(hour=8).timestamp() - now) / (365 * 86400)

    def delta(k, call):
        n = NormalDist().cdf((math.log(90_000 / k) + 0.5 * 0.36 * t) / (0.6 * math.sqrt(t)))
        return n if call else n - 1

    ks = range(50_000, 130_001, 1_000)
    assert wc["strike"] == min((k for k in ks if k > sc["strike"]), key=lambda k: abs(delta(k, True) - 0.10))
    assert sp["delta"] == pytest.approx(delta(86_000, False), abs=1e-9) and sp["forward"] == 90_000
    assert wp["strike"] < sp["strike"] < 90_000 <= sc["strike"] < wc["strike"]


def test_a_wing_never_reuses_the_short_strike_even_when_its_delta_is_nearest():
    only = [k for k in range(50_000, 130_001, 1_000) if k in (86_000, 70_000, 94_000, 120_000)]
    _, wp, _, wc = pick(strikes=only)
    assert (wp["strike"], wc["strike"]) == (70_000, 120_000)


def test_a_coin_is_skipped_when_a_leg_has_no_mark_or_no_wing():
    rows = chain(at(FRI, 8, 6))
    bad = [r | {"mark_price": 0.0} if r["instrument_name"].endswith("-81000-P") else r for r in rows]
    with pytest.raises(options.Skip, match="mark"):
        options.legs_for(bad, "BTC", NEXT.replace(hour=8), at(FRI, 8, 6))
    with pytest.raises(options.Skip, match="leg"):
        options.legs_for(chain(at(FRI, 8, 6), strikes=[86_000, 94_000]), "BTC", NEXT.replace(hour=8), at(FRI, 8, 6))
    with pytest.raises(options.Skip, match="leg"):   # another expiry only
        options.legs_for(chain(at(FRI, 8, 6), expiry=NEXT + timedelta(days=7)), "BTC", NEXT.replace(hour=8), at(FRI, 8, 6))


# ── fills, fees, 1R, size (worked example: index 100,000) ─────
def leg(kind, k, d, mark, call, sign):
    return {"kind": kind, "name": f"BTC-X-{k}", "strike": float(k), "call": call, "sign": sign, "delta": d, "iv": 60.0,
            "mark": mark, "bid": None, "ask": None, "forward": 100_000.0}


E = [leg("short_put", 90_000, -0.30, 0.0100, False, -1), leg("wing_put", 85_000, -0.10, 0.0020, False, 1),
     leg("short_call", 110_000, 0.30, 0.0090, True, -1), leg("wing_call", 115_000, 0.10, 0.0015, True, 1)]


def test_fills_cross_the_measured_half_spread_and_fees_cap_at_12_5_percent():
    pos = options.size("BTC", [dict(x) for x in E], 100_000.0, 100_000.0)
    fills = [x["fill"] for x in pos["legs"]]
    assert fills == pytest.approx([970.0, 213.0, 873.0, 159.75])                 # sold at mark x 0.97, bought at x 1.065
    assert pos["credit"] == pytest.approx(1470.25)
    assert [x["fee"] for x in pos["legs"]] == pytest.approx([30.0, 26.625, 30.0, 19.96875])   # 3 bp = 30, or 12.5% of the fill
    assert pos["fees_in"] == pytest.approx(106.59375)
    eth = options.size("ETH", [dict(x) for x in E], 100_000.0, 100_000.0)
    assert eth["legs"][0]["fill"] == pytest.approx(1000 * (1 - 0.029))           # ETH has its own table


def test_half_spread_table_by_absolute_delta():
    h = options.half
    assert (h("BTC", 0.0), h("BTC", 0.039), h("BTC", 0.04), h("BTC", 0.30), h("BTC", 0.5), h("BTC", 0.9)) == \
        (0.212, 0.212, 0.086, 0.030, 0.017, 0.017)
    assert (h("ETH", -0.10), h("ETH", -0.20)) == (0.060, 0.045)


def test_one_r_and_quantity_floor_to_a_hundredth_of_a_coin():
    pos = options.size("BTC", [dict(x) for x in E], 100_000.0, 100_000.0)
    assert pos["width"] == 5_000 and pos["one_r"] == pytest.approx(3669.34375)  # 5,000 - credit + fees + 2 x 0.00015 x 110,000
    assert pos["risk_usd"] == pytest.approx(250.0) and pos["qty"] == 0.06        # 250 / 3,669 = 0.0681
    assert options.size("BTC", [dict(x) for x in E], 100_000.0, 200_000.0)["qty"] == 0.13  # 0.1363
    with pytest.raises(options.Skip, match="qty"):                                 # 25 / 3,669 = 0.0068: rounds to 0
        options.size("BTC", [dict(x) for x in E], 100_000.0, 10_000.0)
    cheap = [dict(x, mark=0.0001 if x["kind"].startswith("short") else 0.02) for x in E]
    with pytest.raises(options.Skip, match="credit"):
        options.size("BTC", cheap, 100_000.0, 100_000.0)


# ── settlement ───────────────────────────────────────────────
@pytest.mark.parametrize("p, payoff, dfee", [
    (100_000, 0.0, 0.0),                       # inside the shorts: everything expires worthless
    (88_000, 2_000.0, 13.2),                   # between short put and wing: only the short put is in the money
    (80_000, 5_000.0, 24.0),                   # past the wing: capped at the width, both put legs pay a delivery fee
    (120_000, 5_000.0, 36.0),                  # past the call wing
    (89_990, 10.0, 1.25),                      # delivery fee capped at 12.5% of a 10 USD intrinsic
])
def test_settlement_payoff_delivery_fees_pnl_and_r(p, payoff, dfee):
    pos = options.size("BTC", [dict(x) for x in E], 100_000.0, 100_000.0)
    done = options.settle(pos, float(p))
    assert done["payoff"] == pytest.approx(payoff) and done["delivery_fees"] == pytest.approx(dfee)
    per_unit = 1470.25 - payoff - 106.59375 - dfee
    assert done["pnl"] == pytest.approx(0.06 * per_unit) and done["r"] == pytest.approx(per_unit / 3669.34375)
    assert done["win"] is (per_unit > 0) and done["delivery"] == p


# ── the paper route ──────────────────────────────────────────
def closed(rs, opened=None):
    opened = opened or at(FRI, 8, 6)
    return {"trades": [{"opened": opened, "r": r} for r in rs]}


def test_route_state_follows_risk_yamls_kill_and_promote_rule():
    state = lambda rs, **kw: options.route(closed(rs, **kw))["state"]
    assert state([-1.0] * 4) == "running" and state([-1.0] * 5) == "killed"        # -5R total
    assert state([0.3, -0.31] * 15) == "killed"                                    # 30 trades averaging below 0R
    assert state([0.1] * 30) == "running" and state([0.2] * 30) == "promote"       # +0.15R at 30 trades
    assert options.route(closed([0.2] * 30))["risk_pct"] == 0.25
    assert state([-1.0] * 9, opened=at(datetime(2026, 12, 11, tzinfo=UTC), 8)) == "running"   # before the route began
    assert options.RULE == "crypto-options-v36-condor" and options.SINCE == "2026-12-13"


# ── the job: guards, the window, one position a coin ──────────
def books(api, now):
    """Two Fridays listed, as Deribit does: the job must pick the one 7 days out and ignore the other."""
    d = datetime.fromtimestamp(now, UTC)
    e1 = d.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=(4 - d.weekday()) % 7)
    e1 += timedelta(days=7) if e1.replace(hour=8) <= d else timedelta(0)
    both = lambda **kw: chain(now, expiry=e1, **kw) + chain(now, expiry=e1 + timedelta(days=7), **kw)
    api.books = {"BTC": both(), "ETH": both(index=3_000.0, strikes=range(2_000, 4_001, 50), coin="ETH")}


def tick(world, day, h, m=0):
    now = at(day, h, m)
    books(world, now)
    options.tick(now)
    return bot._read(options.FILE, {})


def test_nothing_runs_while_paused_or_with_the_lid_shut(world, monkeypatch):
    bot.save_settings(running=False)
    assert tick(world, FRI, 8, 6) == {} and world.calls == []
    bot.save_settings(running=True, now=0.0)
    monkeypatch.setattr(bot, "lid_closed", lambda: True)
    assert tick(world, FRI, 8, 6) == {} and world.calls == []


def test_a_check_inside_the_window_enters_both_coins_with_the_full_log(world):
    led = tick(world, FRI, 8, 6)
    assert [p["coin"] for p in led["positions"]] == ["BTC", "ETH"] and led["trades"] == []
    p = led["positions"][0]
    assert p["rule"] == options.RULE and p["opened"] == at(FRI, 8, 6) and p["expiry"] == NEXT.replace(hour=8).timestamp()
    assert [x["strike"] for x in p["legs"]] == [86_000, 81_000, 94_000, p["legs"][3]["strike"]]
    assert p["dvol"] == 50.0 and p["dvol_median"] == 50.0 and p["dvol_days"] == 365 and p["regime"] == "bear"
    assert p["index"] == 90_000 and p["forward"] == 90_000 and p["qty"] > 0 and p["one_r"] > 0 and p["credit"] > 0
    assert {"bid", "ask", "iv", "delta", "mark", "fill", "fee"} <= set(p["legs"][0]) and "quoted_credit" in p
    assert [c["outcome"] for c in led["checks"]] == ["entered", "entered"]


def test_f2_off_enters_nothing_and_is_logged_once(world):
    world.dv[FRI.date()] = 49.0
    led = tick(world, FRI, 8, 6)
    assert led["positions"] == [] and [c["outcome"] for c in led["checks"]] == ["f2_off", "f2_off"]
    n = len(world.calls)
    tick(world, FRI, 8, 20)                                    # the same Friday: no second look
    assert len(world.calls) == n


def test_f2_with_under_90_days_of_history_enters_nothing(world):
    world.dv = {d: v for d, v in world.dv.items() if d >= FRI.date() - timedelta(days=60)}
    assert [c["outcome"] for c in tick(world, FRI, 8, 6)["checks"]] == ["f2_history"] * 2


def test_never_enters_late_or_early_or_on_another_day(world):
    assert tick(world, FRI, 8, 4) == {}                              # before 08:05
    assert tick(world, FRI + timedelta(days=1), 8, 6) == {}          # Saturday
    led = tick(world, FRI, 23, 0)                                    # 23:00 sharp is already late
    assert led["positions"] == [] and [c["outcome"] for c in led["checks"]] == ["late", "late"]
    assert world.calls == []                                         # a missed window costs no network call


def test_a_mac_that_wakes_at_noon_still_enters_and_only_once(world):
    """18 December 2026: the bot looked at 12:02 UTC, and the window had closed at 09:00."""
    led = tick(world, FRI, 12, 2)
    assert [(p["id"], p["opened"], p["dvol"]) for p in led["positions"]] == [(f"{c}-20261225", at(FRI, 12, 2), 50.0) for c in ("BTC", "ETH")]
    n = len(world.calls)
    for h, m in ((12, 30), (16, 0), (22, 59), (23, 30)):
        assert tick(world, FRI, h, m)["positions"] == led["positions"]
    assert len(world.calls) == n and [c["outcome"] for c in bot._read(options.FILE, {})["checks"]] == ["entered", "entered"]


def test_the_next_condor_waits_until_the_last_one_is_settled(world):
    tick(world, FRI, 12, 2)
    world.dv |= {NEXT.date(): 50.0}
    led = tick(world, NEXT, 8, 6)                                    # no delivery price yet: neither settled nor replaced
    assert [p["expiry"] for p in led["positions"]] == [NEXT.replace(hour=8).timestamp()] * 2 and led["trades"] == []
    world.delivery = {"btc_usd": [("2026-12-25", 90_000.0)], "eth_usd": [("2026-12-25", 3_000.0)]}
    led = tick(world, NEXT, 14, 0)
    assert len(led["trades"]) == 2 and [p["id"] for p in led["positions"]] == ["BTC-20270101", "ETH-20270101"]
    assert tick(world, NEXT, 20, 0)["positions"] == led["positions"]


def test_one_position_a_coin_and_a_killed_route_enters_nothing(world):
    tick(world, FRI, 8, 6)
    led = tick(world, FRI + timedelta(days=3), 8, 6)                 # Monday: not a Friday, nothing new
    assert len(led["positions"]) == 2
    led |= {"checks": [], "positions": led["positions"][:1], "ran": 0}   # BTC still open, ETH gone; same Friday again
    bot._write(options.FILE, led)
    assert [c["outcome"] for c in tick(world, FRI, 8, 30)["checks"]] == ["open", "entered"]
    led = bot._read(options.FILE, {})
    led |= {"checks": [], "positions": [], "trades": [{"opened": at(FRI, 8), "r": -1.0}] * 5, "ran": 0}
    bot._write(options.FILE, led)
    assert [c["outcome"] for c in tick(world, FRI, 8, 40)["checks"]] == ["killed", "killed"]


def test_a_failing_call_is_logged_and_not_retried_within_five_minutes(world, monkeypatch):
    def boom(method, **p):
        world.calls.append(method)
        raise OSError("deribit down")
    monkeypatch.setattr(options, "_api", boom)
    led = tick(world, FRI, 8, 6)                       # never raises; the other coin and the ledger carry on
    n = len(world.calls)
    assert n >= 1 and led["positions"] == [] and "deribit down" in led["error"]
    tick(world, FRI, 8, 9)
    assert len(world.calls) == n                       # three minutes later: still waiting
    tick(world, FRI, 8, 12)
    assert len(world.calls) > n                        # six minutes later: tries again


def test_daily_marks_then_settlement_at_the_delivery_price(world):
    tick(world, FRI, 8, 6)
    sat = FRI + timedelta(days=1)
    led = tick(world, sat, 8, 6)
    m = led["positions"][0]["marks"]
    assert len(m) == 1 and {"t", "index", "cost", "pnl", "r"} <= set(m[0])
    p = led["positions"][0]
    assert m[0]["pnl"] == pytest.approx(p["qty"] * (p["credit"] - m[0]["cost"] - p["fees_in"]))
    assert m[0]["r"] == pytest.approx(m[0]["pnl"] / (p["qty"] * p["one_r"]))
    assert len(tick(world, sat, 9, 30)["positions"][0]["marks"]) == 1          # once a day
    world.delivery = {"btc_usd": [("2026-12-25", 90_500.0)], "eth_usd": []}   # ETH's row is not up yet
    led = tick(world, NEXT, 8, 6)
    assert [t["coin"] for t in led["trades"]] == ["BTC"] and led["trades"][0]["delivery"] == 90_500.0
    assert led["trades"][0]["r"] > 0 and led["trades"][0]["win"] and led["trades"][0]["closed"] == at(NEXT, 8, 6)
    assert [p["coin"] for p in led["positions"] if p["coin"] == "ETH" and not p.get("closed")] == ["ETH"]
    world.delivery["eth_usd"] = [("2026-12-25", 3_010.0)]
    led = tick(world, NEXT, 8, 12)
    assert sorted(t["coin"] for t in led["trades"]) == ["BTC", "ETH"] and led["positions"] == []


def test_an_expiry_older_than_one_page_of_delivery_prices_still_settles(world):
    # Play off for months: the expiry's row sits past Deribit's newest 100, so the read has to page back to it
    today = date(2026, 12, 13)
    world.delivery = {"btc_usd": [((today - timedelta(days=i)).isoformat(), 1_000.0 + i) for i in range(400)]}
    for back in (0, 9, 60, 75, 150, 399):
        assert options.delivery("BTC", today - timedelta(days=back), today) == 1_000.0 + back
    assert options.delivery("BTC", today + timedelta(days=1), today) is None   # not published yet


def test_a_leg_missing_from_the_book_gives_a_blank_mark_not_a_crash(world):
    pos = options.size("BTC", [dict(x) for x in E], 100_000.0, 100_000.0)
    rows = [{"instrument_name": x["name"], "mark_price": x["mark"], "estimated_delivery_price": 100_000.0} for x in E]
    m = options.mark(pos, rows)                                    # marks equal to entry marks: cost = 1000 + 900 - 200 - 150
    assert m["cost"] == pytest.approx(1550.0) and m["pnl"] == pytest.approx(0.06 * (1470.25 - 1550.0 - 106.59375))
    assert options.mark(pos, rows[:3]) is None


def test_status_block_for_the_api(world, monkeypatch):
    monkeypatch.setattr(broker, "_start_equity", lambda: {"crypto": 100_000.0, "idx": 100e6})
    tick(world, FRI, 8, 6)
    st = bot.status("crypto")["options"]
    assert st["rule"] == options.RULE and st["route"]["state"] == "running" and len(st["open"]) == 2 and st["closed"] == []
    assert bot.status("idx").get("options") is None


# ── the live ledger stays untouched ──────────────────────────
def test_tests_never_touch_the_live_ledger(world, tmp_path):
    digest = lambda: hashlib.sha256(LIVE.read_bytes()).hexdigest() if LIVE.exists() else None
    before = digest()
    tick(world, FRI, 8, 6)
    assert options.FILE == "options.json" and bot._dir() == tmp_path / "bot" and (tmp_path / "bot" / "options.json").is_file()
    assert Path(bot.LEDGER) == tmp_path / "paper.json" and digest() == before


def test_equity_is_the_crypto_paper_accounts():
    assert options.equity() == 100_000.0

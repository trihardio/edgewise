"""Coin Pick Book: the lab's facts and score again, and an account that trades only the difference in units."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import coin_pick_book as cp

FIX = Path(__file__).parent / "fixtures/round22"
T0 = 20_000 * cp.DAY + cp.FILL + cp.LAG  # 04:02:30 UTC


def test_the_36_facts_are_the_labs():
    # 36 coins, 100 days to 21 December 2026: the last day of picks_coins/data/facts_clean.npz
    z = np.load(FIX / "coin_pick_facts.npz")
    days, names = pd.DatetimeIndex(z["days"], tz="UTC"), list(z["names"])
    D = {k: pd.DataFrame(z[k].astype(float), days, names) for k in ("close", "high", "low", "qv", "taker", "fund", "oiv", "ls", "tta", "age")}
    F = cp.facts(D, pd.DataFrame(z["member"], days, names))
    assert list(F) == list(z["facts"]) and len(F) == 36
    for k, lab in zip(F, z["lab"], strict=True):
        assert np.allclose(F[k][-1], lab, rtol=2e-3, atol=1e-6, equal_nan=True), k


def test_the_score_is_the_labs():
    # the ranks of every fact in the slice of 8 to 21 December 2026, and the lab's score of one of the 16 books on the 21st
    z = np.load(FIX / "coin_pick_scores.npz")
    F = {k: np.where(r > 0, r, np.nan).astype("float32") for k, r in zip(z["facts"], z["ranks"], strict=True)}
    got = cp.scores(F, z["u"], ["2026"] * 14)
    assert len(got) == 16 and np.array_equal(got[13], z["lab"], equal_nan=True)
    with pytest.raises(RuntimeError, match="no facts were chosen for 2031"):
        cp.scores(F, z["u"], ["2031"] * 14)


def test_the_choice_of_2026_is_the_labs():
    # b5c.log, rule t2 for 2026
    said = "+buy_oi7 +buy_oi28 -fund3 +taker3 +taker7 -fund7 +taker14 -fund14 -fund1 -fund_chg +taker28 -size +illiq +high20 -crowd7 +ret3 +taker_chg +high90"
    v = next(x for x in cp.PICKS["2026"] if x["name"] == "t2")
    assert " ".join(("+" if s > 0 else "-") + k for k, s in v["groups"][0].items()) == said
    assert [len(cp.PICKS[y]) for y in ("2026", "2027")] == [8, 8]


def test_a_slice_is_half_a_side_with_capped_short_stops_and_no_banned_long():
    names = [f"C{i:02d}USDT" for i in range(40)]
    p, move = pd.Series(np.arange(1, 41) / 40, names), pd.Series(.1, names)
    move["C00USDT"] = .4  # the worst coin swings four times as much
    rule = {"up95": 1.9, "up98": 2.7, "dn95": -2.1, "dn98": -3.0}
    got = {(x["sym"], x["side"]): x for x in cp.slice_of([p, p], move, rule, {"C39USDT"}, set(names) - {"C38USDT"})}
    longs, shorts = ([s for s, side in got if side == want] for want in ("long", "short"))
    assert longs == [f"C{i}USDT" for i in range(29, 38)] and shorts == [f"C{i:02d}USDT" for i in range(10)]  # C38 does not trade: nobody takes its place
    assert sum(x["share"] for x in got.values() if x["side"] == "long") == pytest.approx(.5)
    assert got["C00USDT", "short"]["share"] == pytest.approx(got["C01USDT", "short"]["share"] / 4)
    assert got["C00USDT", "short"]["stop"] == .6 and got["C01USDT", "short"]["stop"] == pytest.approx(np.expm1(.27))
    assert got["C30USDT", "long"]["stop"] == pytest.approx(1 - np.exp(-.3)) and got["C30USDT", "long"]["target"] == pytest.approx(np.expm1(.19))


def test_the_stop_counts_first_and_a_gap_fills_at_the_open():
    long = {"qty": 2.0, "stop": 90.0, "target": 120.0, "from": 5}
    assert cp.leaves(long, [(4, 100, 130, 80), (5, 100, 119, 91)]) is None  # the hour before the entry does not count
    assert cp.leaves(long, [(5, 100, 125, 85)]) == (5, 90.0, "stop")
    assert cp.leaves(long, [(5, 80, 85, 75)]) == (5, 80, "stop") and cp.leaves(long, [(6, 123, 124, 122)]) == (6, 123, "target")
    short = {"qty": -2.0, "stop": 110.0, "target": 80.0, "from": 5}
    assert cp.leaves(short, [(5, 100, 115, 70)]) == (5, 110.0, "stop") and cp.leaves(short, [(5, 100, 105, 79)]) == (5, 80.0, "target")
    assert cp.leaves(short, [(5, 112, 113, 111)]) == (5, 112, "stop")


class Market:
    """Prices, hourly bars and funding that a test sets by hand."""

    def __init__(self, monkeypatch, tmp_path):
        self.px, self.bars, self.stamps, self.picks = {"AUSDT": 100.0, "LTCUSDT": 50.0}, {}, {}, []
        for where, what, fn in (
                (bot, "DIR", tmp_path), (bot, "settings", lambda *a: {"running": True}), (bot, "lid_closed", lambda: False),
                (cp.fb, "prices", lambda: dict(self.px)), (cp.fb, "coins", lambda: ["AUSDT", "LTCUSDT"]),
                (cp.fb, "paid", lambda held, since, now: {s: self.stamps.get(s, []) for s in held}),
                (cp, "touched", lambda L, hour: sorted({t["sym"] for t in L["trades"]})),
                (cp, "bars", lambda s, first, n: [(h, *self.bars.get((s, h), (self.px[s],) * 3)) for h in range(first, first + n)]),
                (cp, "plan", lambda now: {"day": f"{cp.cb._today(now):%Y-%m-%d}", "bans": {}, "picks": self.picks})):
            monkeypatch.setattr(where, what, fn)

    def tick(self, now):
        cp.tick(now)
        return json.loads((bot.DIR / cp.FILE).read_text(encoding="utf-8"))


def pick(sym, side, share=.5, stop=.2, target=.3):
    return {"sym": sym, "side": side, "share": share, "stop": stop, "target": target}


def test_a_coin_that_stays_is_not_closed_and_bought_again(monkeypatch, tmp_path):
    m = Market(monkeypatch, tmp_path)
    m.picks = [pick("AUSDT", "long"), pick("LTCUSDT", "short")]
    for d in range(7):
        L = m.tick(T0 + d * cp.DAY)
        assert L["error"] is None and len(L["trades"]) == 2 * (d + 1)
    full, cost = L["positions"]["AUSDT"]["qty"], L["days"][0]["cost"]
    assert cost == pytest.approx(1e5 / 7 * .0015, abs=.01) and full == pytest.approx(500, rel=.01)
    L = m.tick(T0 + 7 * cp.DAY)  # the first slice leaves and the same coins come back: only the drift of the account is traded
    assert (L["days"][-1]["left"], L["days"][-1]["entered"]) == (2, 2) and L["days"][-1]["cost"] < .02 * cost
    assert L["positions"]["AUSDT"]["qty"] == pytest.approx(full, rel=.001)
    n = len(L["days"])
    assert len(m.tick(T0 + 7 * cp.DAY + 60)["days"]) == n  # once a day


def test_a_stop_fills_at_its_level_and_later_funding_is_given_back(monkeypatch, tmp_path):
    m = Market(monkeypatch, tmp_path)
    m.picks = [pick("AUSDT", "long"), pick("LTCUSDT", "short")]
    L = m.tick(T0)
    q, eq, hour = L["positions"]["AUSDT"]["qty"], L["equity"], T0 // 3600
    m.bars["AUSDT", hour + 1] = (100.0, 101.0, 79.0)
    m.px["AUSDT"] = 85.0
    paid = lambda h: {"fundingTime": (hour + h) * 3_600_000, "fundingRate": .001, "markPrice": 85.0}
    m.stamps = {"AUSDT": [paid(2), paid(4)]}  # it left in the hour that ends at the first stamp, so it pays that one only
    L = m.tick(T0 + 4 * 3600)
    assert [t["sym"] for t in L["trades"]] == ["LTCUSDT"] and list(L["positions"]) == ["LTCUSDT"] and L["error"] is None
    assert L["equity"] == pytest.approx(eq + q * (80 - 100) - q * 85 * .001 - q * 80 * .0015)
    assert L["coins"]["AUSDT"] == pytest.approx(-q * 100 * .0015 + q * (80 - 100) - q * 85 * .001 - q * 80 * .0015)


def test_a_missing_price_or_bar_changes_nothing_and_a_delisted_coin_leaves(monkeypatch, tmp_path):
    m = Market(monkeypatch, tmp_path)
    m.picks = [pick("AUSDT", "long"), pick("LTCUSDT", "short")]
    m.tick(T0)
    del m.px["AUSDT"]
    L = m.tick(T0 + 3600)
    assert "no price for AUSDT" in L["error"] and len(L["trades"]) == 2 and L["next_try"] > T0
    monkeypatch.setattr(cp.fb, "coins", lambda: ["LTCUSDT"])
    L = m.tick(L["next_try"] + 1)
    assert L["error"] is None and list(L["positions"]) == ["LTCUSDT"] and L["equity"] == pytest.approx(1e5 - 1e5 / 7 * .0015 - 1e5 / 14 * .0015)
    monkeypatch.setattr(cp, "bars", lambda *a: [])
    assert "hourly bars not read: LTCUSDT" in m.tick(T0 + 3 * 3600)["error"]


def test_the_plan_is_made_before_four_and_a_deep_fall_closes_the_account(monkeypatch, tmp_path):
    m = Market(monkeypatch, tmp_path)
    m.picks = [pick("AUSDT", "long", 7.0, stop=.9)]  # the whole account in one coin
    early = m.tick(T0 - 1800)
    assert early["plan"] and not early["trades"] and early["days"] == []
    m.tick(T0)
    m.px["AUSDT"] = 70.0
    L = m.tick(T0 + cp.DAY)
    assert L["killed"] and not L["positions"] and not L["trades"]
    s = cp.status()
    assert s["state"] == "killed" and s["halt_pct"] == cp.HALT and s["tier"] == "WIN" and s["tested"]["year_pct"] == 35.4


def test_one_request_says_which_coins_need_their_hours(monkeypatch):
    L = {"hour": 100, "trades": [{"sym": s, "stop": 90.0, "target": 120.0} for s in ("QUIET", "HIT", "NEW")]}
    monkeypatch.setattr(cp, "_get", lambda url: [{"symbol": "QUIET", "highPrice": "119", "lowPrice": "91"}, {"symbol": "HIT", "highPrice": "121", "lowPrice": "91"}])
    assert cp.touched(L, 101) == ["HIT", "NEW"]
    assert cp.touched(L, 130) == ["HIT", "NEW", "QUIET"]  # after a night without a look the last 24 hours are not enough

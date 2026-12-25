"""Small Coin Carry, best five versions (forwardtest/small_coin_carry_five.py) against the reviewer's engine, round23/review_all_versions/cx.py."""
import copy
import json
import urllib.error

import pytest
import test_small_coin_carry as one

from lemma.forwardtest import bot
from lemma.forwardtest import small_coin_carry as sc
from lemma.forwardtest import small_coin_carry_five as five

WANT = json.loads((bot.ROOT / "tests/fixtures/round23/small_coin_carry_five.json").read_text(encoding="utf-8"))
NEW_YEAR = 20089                                                 # 1 January 2025


def play(p, L, day, rules):
    now, rate = p.now(day), p.m["rates"][day - p.m["first"]]
    spot, perp = p.market()
    five.apply(L, spot, perp, five.find(spot, perp, L["pairs"], rules, rate, now, L["last"] or now), rules, rate, now)


def rules_of(i, day):
    plan = WANT[i]["plan"]
    return plan["2025" if "2025" in plan and day >= NEW_YEAR else min(plan)]


@pytest.mark.parametrize("i", range(len(WANT)), ids=[w["key"] for w in WANT])
def test_the_reviewers_days_come_out_again(monkeypatch, i):
    """25 days in a row over a New Year, a removed coin (FTM, 13 January 2025) and margin calls (December 2026): the same account every day."""
    p, L, equity = one.live(monkeypatch, i), copy.deepcopy(sc.BLANK), []
    for day in range(p.m["start"], p.m["end"] + 1):
        rules = rules_of(i, day)
        play(p, L, day, rules)
        equity.append(L["equity"] / 100_000)
        assert {h["v"] for h in L["pairs"]} <= {five.name(r) for r in rules}
        assert sum(map(sc.tied, L["pairs"])) <= L["equity"] * 1.001
    assert equity[1:-1] == pytest.approx(WANT[i]["growth"][:len(equity) - 2], abs=2e-6)
    why = {t["why"] for t in L["trades"]}
    assert ({"a leg stopped trading", "its version was not picked again"} if i == 0 else {"margin call"}) <= why
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.5)
    assert sum(t["pnl"] for t in L["trades"]) + sum(h["pnl"] for h in L["pairs"]) < L["equity"] - 100_000 + sum(d["cost"] for d in L["days"])


def tables(price):
    spot = {v: {} for v in sc.SPOT} | {"gate": {"AAA": {"sym": "AAA_USDT", "m": 1.0, "price": price, "day": 1e9}}}
    perp = {v: {} for v in sc.PERP} | {"bybit": {"AAA": {"sym": "AAAUSDT", "m": 1.0, "price": price, "day": 1e9}}}
    return spot, perp


def facts(best=(), sig=0.01, **more):
    return {"sig": {7: {("bybit", "AAA"): sig}, 14: {("bybit", "AAA"): sig}}, "rows": {}, "high": {}, "last": {}, "best": list(best)} | more


A, B = ({"n": n, "slots": 10, "hold": 20, "leave": 0.0, "swap": True} for n in (7, 14))


def test_opposite_trades_of_two_versions_are_not_paid_for():
    """A sells the pair and B buys the same one that day: nothing changes hands, so the account pays nothing."""
    spot, perp = tables(1.0)
    L = copy.deepcopy(sc.BLANK)
    five.apply(L, spot, perp, facts([(0.1, "AAA", "gate", "bybit", 0.01, (7, 20))]), [A, B], 0.0, sc.DAY)
    (h,), before = L["pairs"], L["equity"]
    assert h["v"] == five.name(A) and h["legs"] == {"spot": ["AAA_USDT", 1.0], "perp": ["AAAUSDT", 1.0]}
    q = h["q"] * before / 100_000                                # B's fifth is counted from today's account
    F = facts([(0.1, "AAA", "gate", "bybit", 0.01, (14, 20))])
    F["sig"][7] = {("bybit", "AAA"): -0.01}
    five.apply(L, spot, perp, F, [A, B], 0.0, 2 * sc.DAY)
    (h,) = L["pairs"]
    assert h["v"] == five.name(B) and h["q"] == pytest.approx(q) and L["trades"][0]["why"] == "the funding faded"
    assert before - L["equity"] == pytest.approx(sc.trip("gate", "bybit", "AAA") * (100_000 - before) / 100_000 * h["n0"], rel=0.01)


def test_a_dead_leg_closes_at_the_last_close_or_at_the_look_before(monkeypatch):
    spot, perp = tables(1.0)
    L = copy.deepcopy(sc.BLANK)
    five.apply(L, spot, perp, facts([(0.1, "AAA", "gate", "bybit", 0.01, (7, 20))]), [A, B], 0.0, sc.DAY)
    now_spot, now_perp = tables(0.9)[0], {v: {} for v in sc.PERP}
    monkeypatch.setattr(sc, "spot_days", lambda *a: {})
    monkeypatch.setattr(sc, "stamps", lambda p, syms, since, now: {s: [(int(2 * sc.DAY), 0.02)] for s in syms})
    monkeypatch.setattr(sc, "perp_days", lambda *a: {1: (1.1, 0.95, 5.0), 2: (0.95, 0.95, 0.0)})   # the second bar is a frozen price
    M, now = copy.deepcopy(L), 2 * sc.DAY + 300.0
    F = five.find(now_spot, now_perp, L["pairs"], [A, B], 0.0, now, L["last"])
    assert F["last"] == {("perp", "bybit", "AAA"): 0.95} and F["high"]["bybit", "AAA"] == 1.1
    five.apply(L, now_spot, now_perp, F, [A, B], 0.0, now)
    (t,) = L["trades"]
    assert (t["exit"], t["exit_perp"], t["why"]) == (0.9, 0.95, "a leg stopped trading") and t["funding"] == pytest.approx(0.02 * t["size"], rel=1e-3)

    def bad(code):
        def ask(*a):
            raise urllib.error.HTTPError("", code, "", None, None)
        return ask

    monkeypatch.setattr(sc, "perp_days", bad(400))               # the exchange no longer knows the name
    F = five.find(now_spot, now_perp, M["pairs"], [A, B], 0.0, now, M["last"])
    five.apply(M, now_spot, now_perp, F, [A, B], 0.0, now)
    assert (M["trades"][0]["exit"], M["trades"][0]["exit_perp"]) == (1.0, 1.0) and M["pairs"] == []
    monkeypatch.setattr(sc, "perp_days", bad(429))               # too many requests is no answer
    with pytest.raises(urllib.error.HTTPError):
        five.ended("perp", "bybit", "AAAUSDT", 1.0, now)


def test_a_real_tick(monkeypatch, tmp_path):
    """The whole path from the exchanges' answers to the ledger, next to the live book and without touching its file or its names."""
    paid = lambda syms, since, now: {s: [{"fundingTime": d * sc.DAY * 1000 + 3, "fundingRate": "0.003" if s == "1000AAAUSDT" else "0"}
                                         for d in range(int(since // sc.DAY) + 1, int(now // sc.DAY) + 1)] for s in syms}
    many = {f"C{i}USDT" for i in range(900)}
    for where, what, how in ((bot, "DIR", tmp_path), (bot, "settings", lambda *a: {"running": True}), (bot, "lid_closed", lambda: False),
                             (sc.time, "time", lambda: one.NOW), (sc, "HYPER_EVERY", 0), (sc, "read", one.exchange), (sc.fb, "paid", paid),
                             (sc, "listed", lambda: ({"1000AAAUSDT", "BBBUSDT", *many}, many)), (sc, "bill", lambda now: 0.045 / 365)):
        monkeypatch.setattr(where, what, how)
    five.tick(one.NOW)
    s = five.status()
    assert s["error"] is None and s["rule"] == five.RULE and s["tested"] == five.TESTED and len(s["pairs"]) == 5
    assert [(p["symbol"], p["side"]) for p in s["positions"]] == [("GATE:AAAUSDT", "long"), ("BINANCE:AAAUSDT.P", "short")]
    assert s["positions"][0]["weight"] == pytest.approx(0.075, abs=1e-3) and s["used_pct"] == pytest.approx(10, abs=0.1)   # five fifths of one place
    assert [f.name for f in tmp_path.glob("*carry*.json")] == [five.FILE] and sc.FILE == "small_coin_carry.json"
    monkeypatch.setattr(sc, "read", lambda *a, **k: 1 / 0)
    five.tick(one.NOW + 60)                                      # one look a day
    assert five.status()["error"] is None
    five.tick(one.NOW + sc.DAY)
    assert "ZeroDivisionError" in five.status()["error"] and len(five.status()["pairs"]) == 5


def test_every_year_needs_its_own_five():
    assert all(len(v) == 5 == len({five.name(r) for r in v}) for v in five.CONFIG["picks"].values())
    assert five.pick(1_798_000_000) == five.CONFIG["picks"]["2026"] and five.pick(1_800_000_000) == five.CONFIG["picks"]["2027"]
    with pytest.raises(RuntimeError, match="2028"):
        five.pick(1_830_400_000)

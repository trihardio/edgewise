"""Shared Coin Account: the real `tick()` on ledgers of the real books, written to tmp_path, with prices and funding made up."""

import json

import pytest

from lemma.forwardtest import (
    bot,
    bounce_short,
    flow_book,
    flow_machine,
    flow_v2,
    listing_short,
    ml_crypto,
)
from lemma.forwardtest import shared_coins as sc

DAY = 20_811 * 86_400
T = DAY + 5 * 3600 + 600  # 05:10 UTC: the daily books are done
V2, FM, ML = flow_v2.FILE, flow_machine.FILE, ml_crypto.FILES[ml_crypto.BOOK]
B = "BINANCE:{}USDT.P".format


class Market:
    def __init__(self, path):
        self.path, self.px, self.stamps, self.asked = path, {"BTCUSDT": 50_000.0, "AAAUSDT": 10.0, "CCCUSDT": 2.0, "DOGEUSDT": 0.1}, {}, 0

    def prices(self):
        self.asked += 1
        return dict(self.px)

    def paid(self, held, since, now):
        return {s: [r for r in self.stamps.get(s, []) if since < r["fundingTime"] / 1000 <= now] for s in held}

    def book(self, file, qty, t=T - 60, equity=100_000.0, since=DAY - 86_400, **more):
        """A book's ledger as flow_book writes it."""
        pos = {s: {"qty": q, "price": self.px[s], "weight": q * self.px[s] / equity} for s, q in qty.items()}
        day = {"day": "x", "t": t, "equity": equity, "ret_pct": 0.0}
        (self.path / file).write_text(json.dumps(flow_book.BLANK | {"since": since, "last": t, "equity": equity, "positions": pos, "days": [day]} | more))

    def tick(self, now=T):
        sc.tick(now)
        return self.ledger()

    def ledger(self):
        f = self.path / sc.FILE
        return json.loads(f.read_text()) if f.exists() else None


@pytest.fixture
def m(tmp_path, monkeypatch):
    market = Market(tmp_path)
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(flow_book, "prices", market.prices)
    monkeypatch.setattr(flow_book, "paid", market.paid)
    sc._first_look.clear()
    return market


def held(L):
    return {k: p["qty"] for k, p in L["positions"].items()}


def test_opposite_orders_cancel_and_the_saving_is_their_cost(m):
    m.book(V2, {"AAAUSDT": 1000, "BTCUSDT": 0.2})
    m.book(FM, {"AAAUSDT": -1000, "CCCUSDT": 5000})
    L = m.tick()
    assert held(L) == pytest.approx({B("BTC"): 0.1, B("CCC"): 2500})                      # half the money each; AAA is gone
    assert L["cost"] == pytest.approx(5000 * 7e-4 + 5000 * 15e-4)
    assert L["apart"] - L["cost"] == pytest.approx(2 * 5000 * 15e-4)
    assert L["equity"] == pytest.approx(100_000 - L["cost"])
    s = sc.status()
    assert s["saving"]["saved"] == 15.0 and s["state"] == "running" and {"tier", "venue", "halt_pct", "tested"} <= set(s)
    assert {b["name"]: (b["asked_gross"], b["asked_net"], b["share"]) for b in s["books"]} == {
        "Flow Book v2": (0.2, 0.2, 0.5), "Flow Machine": (0.2, 0.0, 0.5)}
    asked = m.asked
    m.tick(T + 30)
    assert m.asked == asked                                                               # nothing changed: no network


def test_costs():
    assert [sc.side_cost(k) for k in (B("BTC"), B("AAVE"), B("DOGE"), "BYBIT:1000PEPEUSDT.P")] == pytest.approx([7e-4, 15e-4, 105e-4, 105e-4])


def test_the_account_is_the_sum_of_its_books(m):
    m.book(V2, {"AAAUSDT": 1000, "BTCUSDT": 0.2})
    m.book(FM, {"AAAUSDT": -400, "CCCUSDT": 5000}, equity=80_000)
    first = m.tick()
    m.px |= {"AAAUSDT": 11.0, "CCCUSDT": 1.9}
    m.stamps = {"AAAUSDT": [{"fundingTime": (DAY + 8 * 3600) * 1000, "fundingRate": "0.001", "markPrice": "12"}]}
    L = m.tick(DAY + 8 * 3600 + 200)
    assert held(L) == held(first) and L["cost"] == first["cost"]                          # price drift alone trades nothing
    a, c = held(L)[B("AAA")], held(L)[B("CCC")]
    assert a == pytest.approx(1000 * 0.5 - 400 * 0.5 / 0.8)
    assert L["equity"] - first["equity"] == pytest.approx(a * 1 - c * 0.1 - a * 12 * 0.001)
    m.book(V2, {"AAAUSDT": 1500}, t=T + 90_000)
    m.book(FM, {"AAAUSDT": -900, "CCCUSDT": 5000}, equity=80_000, t=T + 90_000)
    L = m.tick(T + 90_000)                                                                # a new day: money shared out again
    assert L["equity"] == pytest.approx(100_000 + sum(b["added"] - b["apart"] for b in L["books"].values()) + L["apart"] - L["cost"])
    for k, q in held(L).items():
        assert q == pytest.approx(sum(b["qty"].get(k, 0) for b in L["books"].values()))
    assert len(L["days"]) == 2 and L["days"][-1]["saved"] > 0


@pytest.mark.parametrize("fault", ["missing", "broken", "reset", "raises", "nan"])
def test_a_book_that_cannot_be_read_keeps_its_last_coins(m, monkeypatch, fault):
    m.book(V2, {"AAAUSDT": 1000})
    m.book(FM, {"CCCUSDT": 5000})
    before = held(m.tick())
    f = m.path / FM
    if fault == "missing":
        f.unlink()
    elif fault == "broken":
        f.write_text('{"since": 17')
    elif fault == "reset":
        f.write_text(json.dumps(flow_book.BLANK | {"error": "RuntimeError: no prices"}))
    elif fault == "nan":
        m.book(FM, {"CCCUSDT": float("nan")})
    else:
        monkeypatch.setattr(flow_machine, "status", lambda: 1 / 0)
    m.tick(T + 30)
    L = m.tick(DAY + 8 * 3600 + 200)                                                      # the next 4-hour look
    assert held(L) == before and L["error"] is None
    m.book(V2, {"AAAUSDT": 1000}, t=DAY + 86_400 + 150)
    L = m.tick(DAY + 86_400 + 4000)                                                       # the next day's equal money leaves it alone too
    assert held(L)[B("CCC")] == before[B("CCC")]
    lost = next(b for b in sc.status()["books"] if b["name"] == "Flow Machine")
    assert lost["state"].startswith("not readable") and lost["lost_since"]
    if fault in ("reset", "missing"):                                                     # it has traded again: known, and followed
        m.book(FM, {"DOGEUSDT": 1000}, since=DAY + 90_000, t=DAY + 90_000)
        L = m.tick(DAY + 90_600)
        assert B("CCC") not in held(L) and B("DOGE") in held(L) and L["books"][flow_machine.RULE]["lost"] is None


def test_a_late_book_in_error_still_holds_what_its_ledger_says(m):
    m.book(V2, {"AAAUSDT": 1000})
    m.book(FM, {"CCCUSDT": 5000}, t=DAY - 3 * 86_400, error="RuntimeError: funding")
    assert m.tick(T) is None                                                              # it may still trade today
    assert held(m.tick(T + sc.HOLD)) == pytest.approx({B("AAA"): 500, B("CCC"): 2500})


def test_a_book_without_positions_is_a_real_zero(m):
    m.book(V2, {"AAAUSDT": 1000})
    m.book(FM, {"CCCUSDT": 5000})
    m.tick()
    m.book(FM, {})
    L = m.tick(T + 30)
    assert held(L) == pytest.approx({B("AAA"): 500})                                      # its half stays in cash


def test_a_book_stopped_by_its_own_rule_is_closed_and_its_money_moves(m):
    m.book(V2, {"AAAUSDT": 1000})
    m.book(FM, {"CCCUSDT": 5000})
    m.tick()
    m.book(FM, {"CCCUSDT": 5000}, killed=T)                                               # even if its ledger still lists coins
    L = m.tick(T + 30)
    assert held(L) == pytest.approx({B("AAA"): 1000}, rel=1e-3)
    assert {b["name"]: b["share"] for b in sc.status()["books"]} == {"Flow Book v2": 1.0, "Flow Machine": 0.0}
    (m.path / FM).unlink()                                                                # and a lost ledger does not bring it back
    assert set(held(m.tick(DAY + 8 * 3600 + 200))) == {B("AAA")}


def test_bybit_does_not_cancel_binance(m, monkeypatch):
    class Bybit:
        def tickers(self):
            return {"AAAUSDT": {"last": 10.0}}

    monkeypatch.setattr(sc, "Bybit", Bybit)
    asked = []
    monkeypatch.setattr(listing_short, "funding", lambda venue, sym, a, b: asked.append((venue, sym)) or [((DAY + 8 * 3600) * 1000, 0.01)])
    short = {"venue": "bybit", "sym": "AAAUSDT", "coin": "AAA", "size": 10_000.0, "left": 1.0, "entry": 10.0, "price": 10.0, "stop": 14.0, "last": 2,
             "d": 0.4, "opened": T, "late_h": 0.1, "pnl": 0.0}
    m.book(V2, {"AAAUSDT": 1000})
    day = {"day": "x", "t": T, "equity": 1e5, "ret_pct": 0.0, "missed": False}
    m.book(listing_short.FILE, {}, shorts=[short], days=[day])
    L = m.tick()
    assert held(L) == pytest.approx({B("AAA"): 500, "BYBIT:AAAUSDT.P": -500})
    assert L["apart"] == pytest.approx(L["cost"])
    after = m.tick(DAY + 8 * 3600 + 200)
    assert asked == [("bybit", "AAAUSDT")] and after["equity"] - L["equity"] == pytest.approx(500 * 10 * 0.01)  # a short is paid


def test_the_daily_books_wait_for_each_other_and_a_stop_does_not(m):
    short = {"sym": "CCCUSDT", "qty": 2000.0, "btc_qty": 0.08, "btc": 50_000.0, "entry": 2.0, "price": 2.0, "opened": T, "hour": T // 3600,
             "late_h": 0.1, "pnl": 0.0}
    m.book(V2, {"AAAUSDT": 900})
    m.book(ML, {"AAAUSDT": -300})
    m.book(bounce_short.FILE, {}, shorts=[short])
    L = m.tick()
    assert held(L) == pytest.approx({B("AAA"): 200, B("CCC"): -2000 / 3, B("BTC"): 0.08 / 3})
    n = DAY + 86_400 + 400
    m.book(V2, {"AAAUSDT": 1500}, t=n - 100)                                              # V2 has traded today, the ML Book has not
    m.book(bounce_short.FILE, {}, shorts=[])                                              # and the bounce was stopped out
    L = m.tick(n)
    assert held(L) == pytest.approx({B("AAA"): 200})
    m.book(ML, {"AAAUSDT": -1500}, t=n + 900)
    L = m.tick(n + 930)
    assert held(L) == {} or max(map(abs, held(L).values())) < 1e-6                       # both together: they cancel
    m.book(V2, {"AAAUSDT": 3000}, t=n + 86_400)
    assert B("AAA") not in held(m.tick(n + 86_400))
    assert B("AAA") in held(m.tick(n + 86_400 + sc.HOLD))                                 # an hour is enough


def test_its_own_stop_rule_closes_everything_for_good(m):
    m.book(V2, {"AAAUSDT": 9000})
    m.tick()
    m.px["AAAUSDT"] = 8.2
    L = m.tick(DAY + 8 * 3600 + 200)
    assert L["killed"] and held(L) == {} and L["equity"] < 85_000 and sc.status()["state"] == "killed"
    m.book(V2, {"AAAUSDT": 5000})
    assert m.tick(DAY + 12 * 3600 + 200) == L


def test_a_failed_read_leaves_the_account_as_it_was(m, monkeypatch):
    m.book(V2, {"AAAUSDT": 1000})
    L = m.tick()
    m.book(V2, {"AAAUSDT": 2000})
    monkeypatch.setattr(flow_book, "prices", lambda: (_ for _ in ()).throw(RuntimeError("Binance gave only 3 prices")))
    bad = m.tick(T + 30)
    assert "only 3 prices" in bad["error"] and bad | {"error": None, "next_try": 0.0} == L
    monkeypatch.setattr(flow_book, "prices", m.prices)
    assert m.tick(T + 60) == bad                                                          # not again before five minutes
    good = m.tick(T + 30 + sc.RETRY)
    assert good["error"] is None and held(good) == pytest.approx({B("AAA"): 2000 * good["books"][flow_v2.RULE]["scale"]})


def test_it_leaves_the_books_alone_and_knows_all_eleven(m):
    said = [mod.status() for mod in sc.MODULES]
    got = [s["rule"] for x in said for s in (x if isinstance(x, list) else [x])]
    assert sorted(got) == sorted(sc.BOOKS) and len(got) == 11
    m.book(V2, {"AAAUSDT": 1000})
    text = (m.path / V2).read_text()
    m.tick()
    assert (m.path / V2).read_text() == text and {f.name for f in m.path.iterdir()} == {V2, sc.FILE, ".lock"}

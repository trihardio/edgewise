"""Small-Coin Carry on paper (forwardtest/small_coin_carry.py) against the reviewer's rebuild in round20/review_carry."""
import copy
import json

import numpy as np
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import small_coin_carry as sc

DAY = 86_400
FIX = np.load(bot.ROOT / "tests/fixtures/round20/small_coin_carry.npz")
META = json.loads(str(FIX["meta"]))
SPOTS, PERPS = ("binance", "gate", "bybit"), ("binance", "bybit", "hyperliquid")
RULE = {"n": 7, "slots": 10, "hold": 20, "leave": 0.0, "swap": True}


class Panel:
    """Daily bars and funding of real days, read as the live functions read them."""

    def __init__(self, m):
        self.m, a, self.t = m, FIX[m["key"]].astype(float), 0
        self.col = {c: i for i, c in enumerate(m["coins"])}
        self.spot = {v: {"o": a[2 * i], "c": a[2 * i + 1], "q": a[6 + i]} for i, v in enumerate(SPOTS)}
        self.perp = {v: {"o": a[9 + 4 * i], "h": a[10 + 4 * i], "c": a[11 + 4 * i], "f": a[12 + 4 * i], "q": a[21 + i]} for i, v in enumerate(PERPS)}

    def now(self, day, late=300.0):
        self.t = day - self.m["first"]
        return day * DAY + late

    def market(self):
        def table(book, paid):
            o = book["o"][self.t]
            return {c: {"sym": c, "m": 1.0, "price": float(o[j]), "day": -1.0 if paid and np.isnan(book["f"][self.t - 1, j]) else 1e12}
                    for c, j in self.col.items() if o[j] > 0}
        return {v: table(b, False) for v, b in self.spot.items()}, {v: table(b, True) for v, b in self.perp.items()}

    def rows(self, book, keys, sym, start):
        j = self.col[sym]
        return {self.m["first"] + i: tuple(float(book[k][i, j]) for k in keys) for i in range(max(start - self.m["first"], 0), self.t)
                if not np.isnan(book["q"][i, j])}

    def stamps(self, p, syms, since, now):
        f, a = self.perp[p]["f"], max(int(since // DAY) - self.m["first"], 0)
        return {s: [((self.m["first"] + i + 1) * DAY, float(f[i, self.col[s]])) for i in range(a, self.t) if not np.isnan(f[i, self.col[s]])]
                for s in syms}


def live(monkeypatch, i):
    p = Panel(META[i])
    monkeypatch.setattr(sc, "perp_days", lambda v, sym, start: p.rows(p.perp[v], "hcq", sym, start))
    monkeypatch.setattr(sc, "spot_days", lambda v, sym, start: p.rows(p.spot[v], "cq", sym, start))
    monkeypatch.setattr(sc, "stamps", lambda *a: p.stamps(*a))   # a plain function: the five-version account rebinds its names
    return p


def play(p, L, day):
    now, rate = p.now(day), p.m["rates"][day - p.m["first"]]
    spot, perp = p.market()
    sc.apply(L, spot, perp, sc.find(spot, perp, L["pairs"], RULE, rate, now, L["last"] or now), RULE, rate, now)


@pytest.mark.parametrize("i", range(len(META)), ids=[m["key"] for m in META])
def test_the_reviewers_days_come_out_again(monkeypatch, i):
    """25 days in a row: the same pairs in and out on the same days, and the same account every day after costs and funding."""
    p, L, growth = live(monkeypatch, i), copy.deepcopy(sc.BLANK), []
    for day in range(p.m["start"], p.m["end"] + 1):
        play(p, L, day)
        growth.append(L["equity"])
        assert sum(map(sc.tied, L["pairs"])) <= L["equity"] * 1.001                   # never more than the account, but for the day's fees
    assert [g / growth[0] for g in growth[1:-1]] == pytest.approx(p.m["growth"], abs=1e-9)  # his first day carries no cost
    why = {"dead": "a leg stopped trading", "forced": "margin call", "leave": "the funding faded", "swap": "swapped for a better one"}
    want = sorted((c, s, q, a, b, why[w], round(1e5 * pnl, 3)) for c, s, q, a, b, w, pnl in p.m["trades"] if w != "end")
    got = sorted((t["symbol"], t["spot"], t["perp"], int(t["opened"] // DAY), int(t["closed"] // DAY), t["why"], round(t["pnl"], 3)) for t in L["trades"])
    assert [g[:6] for g in got] == [w[:6] for w in want] and len(got) >= 5
    assert [g[6] for g in got] == pytest.approx([w[6] for w in want], abs=0.01)
    assert {(h["c"], h["s"], h["p"]) for h in L["pairs"]} == {(c, s, q) for c, s, q, _, _, w, _ in p.m["trades"] if w == "end"}
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.5)


def test_a_day_slept_through_is_traded_late_and_paid_in_full(monkeypatch):
    p, L = live(monkeypatch, 1), copy.deepcopy(sc.BLANK)
    play(p, L, p.m["start"])
    h = L["pairs"][0]
    c, v, q, price = h["c"], h["p"], h["q"], h["P"]
    play(p, L, p.m["start"] + 3)
    a = p.m["start"] - p.m["first"]
    paid = q * price * p.perp[v]["f"][a:a + 3, p.col[c]].sum()
    gone = next((t for t in L["trades"] if t["symbol"] == c), None)
    assert (gone["funding"] if gone else next(h for h in L["pairs"] if h["c"] == c)["fund"]) == pytest.approx(paid, rel=1e-4)
    assert [d["day"] for d in L["days"]] == ["2026-11-27", "2026-11-30"]


def test_the_stop_rule_closes_every_pair(monkeypatch):
    p, L = live(monkeypatch, 0), copy.deepcopy(sc.BLANK)
    play(p, L, p.m["start"])
    L["peak"] = 130_000.0
    play(p, L, p.m["start"] + 1)
    assert L["killed"] and L["pairs"] == [] and L["positions"] == {}


NOW = 1_798_070_400.0 + 310                                      # 24 December 2026, 00:05 UTC


def exchange(url, body=None, **p):
    """Two coins: AAA pays 0.3% a day on Binance's perp and trades on Gate only; BBB pays nothing. Filler names make the lists long enough."""
    today = int(NOW // DAY)
    names = ["1000AAA", "BBB", *(f"C{i}" for i in range(900))]
    price = {"1000AAA": 2.0, "AAA": 0.002}
    book = lambda n: {"symbol": f"{n}USDT", "bidPrice": str(price.get(n, 5.0)), "askPrice": str(price.get(n, 5.0))}
    if url.endswith("/ticker/24hr"):
        return [{"symbol": f"{n}USDT", "quoteVolume": "9e6"} for n in names]
    if url.endswith("fapi/v1/ticker/bookTicker"):
        return [book(n) for n in names]
    if url.endswith("api/v3/ticker/bookTicker"):
        return [book(n) for n in names[1:]]
    if url.endswith("spot/tickers"):
        return [{"currency_pair": f"{n}_USDT", "highest_bid": str(price.get(n, 5.0)), "lowest_ask": str(price.get(n, 5.0)), "quote_volume": "1e6"}
                for n in ("AAA", *names[1:])]
    if "bybit" in url:
        rows = [{"symbol": f"{n}USDT", "bid1Price": "5", "ask1Price": "5", "turnover24h": "10"} for n in names[1:]]
        return {"retCode": 0, "result": {"list": rows}}
    if body and body["type"] == "metaAndAssetCtxs":
        return [{"universe": [{"name": n} for n in names[1:200]]}, [{"midPx": "5", "dayNtlVlm": "10"} for _ in names[1:200]]]
    assert "1000AAAUSDT" == p.get("symbol") or p.get("currency_pair") == "AAA_USDT", (url, body, p)   # nothing else needs reading
    days = range(today - 31, today + 1)
    if "gateio" in url:
        return [[str(d * DAY), "900000", "0.002", "0.002", "0.002", "0.002", "1", "true"] for d in days]
    return [[d * DAY * 1000, "2", "2.1", "1.9", "2", "1", 0, "8000000"] for d in days]


def test_a_real_tick(monkeypatch, tmp_path):
    """The lists, the bars and the funding as the exchanges send them, and one pair in the ledger."""
    paid = lambda syms, since, now: {s: [{"fundingTime": d * DAY * 1000 + 3, "fundingRate": "0.003" if s == "1000AAAUSDT" else "0"}
                                         for d in range(int(since // DAY) + 1, int(now // DAY) + 1)] for s in syms}
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(sc.time, "time", lambda: NOW)
    monkeypatch.setattr(sc, "HYPER_EVERY", 0)
    monkeypatch.setattr(sc, "read", exchange)
    monkeypatch.setattr(sc, "listed", lambda: ({"1000AAAUSDT", "BBBUSDT", *(f"C{i}USDT" for i in range(900))}, {f"C{i}USDT" for i in range(900)}))
    monkeypatch.setattr(sc.fb, "paid", paid)
    monkeypatch.setattr(sc, "bill", lambda now: 0.045 / 365)
    sc.tick(NOW - 100)                                           # 00:03: too early
    assert not (tmp_path / sc.FILE).exists()
    sc.tick(NOW)
    s = sc.status()
    assert s["error"] is None and s["tier"] == "WIN" and s["state"] == "running"
    assert [(p["symbol"], p["side"]) for p in s["positions"]] == [("GATE:AAAUSDT", "long"), ("BINANCE:AAAUSDT.P", "short")]
    assert s["positions"][0]["weight"] == pytest.approx(0.075, abs=1e-3) and s["used_pct"] == pytest.approx(10, abs=0.1)
    monkeypatch.setattr(sc, "read", lambda *a, **k: 1 / 0)
    sc.tick(NOW + 60)                                            # one look a day
    assert sc.status()["error"] is None
    sc.tick(NOW + DAY)
    assert "ZeroDivisionError" in sc.status()["error"] and len(sc.status()["pairs"]) == 1


def test_every_year_has_its_version():
    assert sc.pick(1_798_000_000) == sc.PICKS["2026"] and sc.pick(1_800_000_000) == sc.pick(1_900_000_000) == sc.PICKS["2027"]

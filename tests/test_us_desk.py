"""US Desk: the lab's scores by the live code, the three parts of one session on made-up bars, and the way from a report to an order."""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_filing_drift_fast import World, ny

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift_fast as ff
from lemma.forwardtest import us_desk as ud
from lemma.forwardtest import us_filings as uf

DAY, NEXT = pd.Timestamp("2026-12-10"), pd.Timestamp("2026-12-11")


def bar(price: float, close: float | None = None, volume: float = 1e6, split: float = 0.0) -> dict[str, float]:
    return {"open": price, "close": close or price, "low": min(price, close or price), "prev": price, "volume": volume, "div": 0.0, "split": split}


def report(sym: str, g: float, mc: float, how: str = "open", at: str = "2026-12-09 17:00:00", **more: object) -> dict:
    return {"sym": sym, "g": g, "s": g, "z": g, "mc": mc, "half": 0.004, "dv": 5e7, "age": 0, "state": "scored", "made": 1.0, "at": at,
            "session": str(DAY.date()), "how": how, **more}


def account(on: bool = True, **more: object) -> dict:
    return copy.deepcopy(ud.BLANK) | {"since": 0.0, "cash": 1e5, "equity": 1e5, "peak": 1e5, "checked": "2026-12-09",
                                      "hedge": {"for": str(DAY.date()), "on": on, "why": "x"}} | more


def scan(*rows: dict) -> dict:
    return {"reports": {str(i): r for i, r in enumerate(rows)}}


def test_the_live_code_gives_the_lab_s_answers() -> None:
    with np.load(Path(__file__).parent / "fixtures/round23/us_desk.npz") as z:
        for facts, lab in zip(z["facts"], z["answers"], strict=True):
            mine = ud.answers(dict(zip(ud.model(2026)["names"], facts, strict=True)), 2026)
            assert mine == pytest.approx(lab, abs=1e-5)


def test_ranks_against_the_table(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(ud, "CACHE", tmp_path)
    past = ud.memory()
    win = ud.window(past, int(uf.sessions().searchsorted(pd.Timestamp("2026-12-24"))))
    best = ud.rank(np.array([win[k][-1] + 1 for k in ud.SCORES]), win)
    assert min(best["g"], best["s"], best["z"]) > 0.999 and len(win["G"]) > 5000
    row = past[past["day"] > "2026-06-01"].iloc[7]
    r = ud.rank(row[ud.SCORES].to_numpy(float), win)
    assert r["G"] == pytest.approx(row["G"], abs=0.6) and 0 <= r["g"] <= 1
    with pytest.raises(RuntimeError, match="too few"):
        ud.window(past, 3000)


def test_one_session_of_the_three_parts() -> None:
    S = scan(report("SMALL", 0.995, 1e8, half=0.01), report("BIG", 0.99, 5e9), report("NOON", 0.99, 5e9, "close", "2026-12-10 11:00:00"))
    L = account()
    ud.play(L, S, {"SMALL": bar(10), "BIG": bar(50, 51), "NOON": bar(40), "TWM": bar(20)}, {}, 0.0, DAY)
    lots = [x for x in L["lots"] if x["sym"] == "SMALL"]
    assert len(lots) == 36 and sum(x["n"] for x in lots) == pytest.approx(L["positions"]["SMALL"]["qty"])  # 2 sizes, 3 cuts, 3 holds, 2 numbers of places
    assert L["positions"]["SMALL"]["paid"] == pytest.approx(1e5 * 18 / 54 * (1 / 10 + 1 / 20), rel=0.01)
    assert L["positions"]["SMALL"]["entry"] == pytest.approx(10 * 1.011 * 1.0005, rel=1e-4)  # half-spread, 10 bps worse, fee
    fund = L["positions"]["TWM"]
    assert fund["qty"] * fund["entry"] == pytest.approx(L["positions"]["SMALL"]["paid"] / 2, rel=0.02)
    t = L["trades"][0]
    assert (t["sym"], t["part"], t["opened"], t["closed"]) == ("BIG", "Report Day", "2026-12-10", "2026-12-10")
    assert t["ret_pct"] == pytest.approx(100 * (51 / 50 - 1 - 0.0025), abs=0.02)
    assert L["positions"]["NOON+"]["paid"] == pytest.approx(1e5 * (1 / 5 + 1 / 10 + 1 / 20) / 3, rel=0.01)  # the most a name may get
    L["hedge"] = {"for": str(NEXT.date()), "on": False, "why": "x"}
    ud.play(L, scan(), {"SMALL": bar(10), "NOON": bar(42), "TWM": bar(20)}, {}, 0.0, NEXT)
    assert set(L["positions"]) == {"SMALL"} and [t["part"] for t in L["trades"]] == ["Report Day", "Hedge", "Session Reports"]


def test_order_caps_are_dollars_and_nothing_is_borrowed() -> None:
    big = scan(*[report(f"B{i}", 0.99, 5e9, dv=2e6) for i in range(20)])
    assert all(o["buy"] * 1e6 <= 2000.01 for o in ud.plan(big, account(equity=1e6, cash=1e6), DAY) if "buy" in o)
    L = account(cash=3000.0)
    got = ud.plan(scan(*[report(f"B{i}", 0.99, 5e9) for i in range(20)]), L, DAY)
    assert sum(o["buy"] for o in got if "buy" in o) * 1e5 == pytest.approx(3000)
    got = ud.plan(scan(*[report(f"S{i}", 0.995, 1e8) for i in range(60)]), account(cash=9000.0), DAY)
    assert sum(o["buy"] for o in got if "buy" in o) * 1.5e5 <= 9000.01  # each dollar brings half a dollar of TWM


@pytest.mark.parametrize("change", [{"age": 3}, {"age": None}, {"made": ny("2026-12-10 09:29")}, {"state": "missed"}, {"session": "2026-12-11"}])
def test_not_bought(change: dict) -> None:
    assert not [o for o in ud.plan(scan(report("X", 0.995, 1e9) | change), account(), DAY) if "buy" in o]


def test_a_report_shortly_before_the_close_is_no_report_day_trade() -> None:
    for at, yes in (("2026-12-09 15:54:00", False), ("2026-12-09 15:55:00", True), ("2026-12-10 08:59:00", True), ("2026-12-12 12:00:00", True), ("2026-12-24 12:56:00", True)):
        assert ud.overnight({"at": at}) == yes


def test_sales_lots_and_the_closing_auction() -> None:
    lots = [{"v": 0, "sym": "A", "n": 60.0, "due": "2026-12-10"}, {"v": 2, "sym": "A", "n": 40.0, "due": "2026-12-28"}]
    hold = {"A": {"qty": 100.0, "paid": 1000.0, "got": 0.0, "day": "2026-11-25", "stop": None, "entry": 10.0, "price": 10.0, "open": 10.0, "half": 0.02}}
    for usual, cost in ((1e6, 0.005), (1e4, 0.02), (None, 0.02)):  # small against the usual auction, large, unknown
        L = account(on=False, lots=copy.deepcopy(lots), positions=copy.deepcopy(hold), cash=99_000.0)
        ud.play(L, scan(), {"A": bar(10), "TWM": bar(20)}, {"A": usual} if usual else {}, 0.0, DAY)
        assert L["positions"]["A"]["qty"] == 40 and [x["v"] for x in L["lots"]] == [2]
        assert L["cash"] == pytest.approx(99_000 + 600 * (1 - cost) * 0.9995)
    L = account(on=False, lots=copy.deepcopy(lots), positions=copy.deepcopy(hold), cash=99_000.0)
    ud.play(L, scan(), {"TWM": bar(20)}, {}, 0.0, DAY)  # no trade: it waits
    assert len(L["lots"]) == 2 and L["positions"]["A"]["qty"] == 100
    ud.play(L, scan(), {"A": bar(5, split=2.0), "TWM": bar(20)}, {}, 0.0, NEXT)
    assert L["positions"]["A"]["qty"] == 80 and L["lots"][0]["n"] == 80


def test_a_buy_without_a_trade_waits_while_the_news_is_fresh() -> None:
    dead = bar(10, volume=0.0)
    for age, bought in ((1, True), (2, False)):
        L = account(on=False)
        ud.play(L, scan(report("A", 0.995, 1e8, age=age)), {"A": dead, "TWM": bar(20)}, {}, 0.0, DAY)
        assert "A" not in L["positions"] and bool(L["wait"]) == bought
        ud.play(L, scan(), {"A": bar(10), "TWM": bar(20)}, {}, 0.0, NEXT)
        assert ("A" in L["positions"]) == bought and not L["wait"]


def test_from_the_report_to_the_ledger(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    w = World(monkeypatch, tmp_path)
    monkeypatch.setattr(ud, "CACHE", tmp_path / "desk")
    funds = w.yahoo
    monkeypatch.setattr(ff.sb, "yahoo", lambda names, since: funds(names, since) | {"TWM": funds(["IWM"], since)["IWM"]})
    monkeypatch.setattr(uf, "index_days", lambda since, upto: [])

    def tick(when: str) -> tuple[dict, dict]:
        w.tick(when)
        ud.tick(ny(when))
        return ud.load(), bot._read(ud.BOOK.file, {})

    _, L = tick("2026-12-09 23:00")
    assert L["equity"] == 1e5 and not L["orders"]
    w.report("VRA", "2026-12-09 18:05:00", "2026-12-10")
    S, L = tick("2026-12-09 23:11")
    r = S["reports"][w.lab.events["VRA"]["report"]]
    assert S["error"] is None and r["state"] == "scored" and r["mc"] > 5e7 and 0 < r["g"] <= 1
    assert tuple(ud.memory().iloc[-1][["cik", "day"]]) == (r["cik"], "2026-12-09")
    S["reports"] = {k: x | {"g": 0.995, "age": 0} for k, x in S["reports"].items()}  # whatever its rank: a pick from here on
    ff.save(S, ud.CACHE)
    _, L = tick("2026-12-09 23:30")
    assert L["orders"][0]["sym"] == "VRA" and not L["positions"]
    _, L = tick("2026-12-10 18:00")
    assert L["error"] is None and L["positions"]["VRA"]["day"] == "2026-12-10" and L["hedge"]["for"] == "2026-12-11"
    before = copy.deepcopy(L)
    _, L = tick("2026-12-10 18:05")
    assert L == before
    s = ud.status()
    assert s["positions"][0]["symbol"] == "VRA" and "closes" not in s["positions"][0] and s["tested"]["year_pct"] == 34.5


def test_a_year_without_models_or_a_hedge_stops() -> None:
    assert (ud.trail(2026), ud.trail(2027)) == (0, 126) and len(ud.model(2027)["names"]) == 98
    with pytest.raises(RuntimeError, match="no hedge picked for 2028"):
        ud.trail(2028)
    with pytest.raises(RuntimeError, match="no models for 2028"):
        ud.model(2028)


def test_a_report_the_feed_missed_comes_from_the_list_of_the_day(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    World(monkeypatch, tmp_path)
    monkeypatch.setattr(ud, "CACHE", tmp_path / "desk")
    now = ny("2026-12-09 23:00")
    ff.save(copy.deepcopy(ff.EMPTY) | {"polled": now})
    listed: list = []
    monkeypatch.setattr(uf, "index_days", lambda since, upto: listed)
    monkeypatch.setattr(uf, "listed", lambda day: {"1": ["A"], "2": ["B"]})
    monkeypatch.setattr(uf, "day_index", lambda day, forms: [("10-Q", c, str(day), f"edgar/data/{c}/x-{c}.txt") for c in "123"])
    monkeypatch.setattr(ff, "accepted", lambda F, cik, day: pd.Timestamp({"1": "2026-12-09 16:30", "2": "2026-12-09 11:00"}[cik]))
    S = ud.load()
    ud.gather(S, now, float("inf"))
    assert not S["reports"] and S["asked"] == now  # not out yet: asked again after half an hour
    listed.append(DAY)
    ud.gather(S, now + 60, float("inf"))
    assert not S["reports"]
    ud.gather(S, now + 1800, float("inf"))
    assert {k: r["state"] for k, r in S["reports"].items()} == {"x-1": "wait", "x-2": "past"} and S["listed"] == "2026-12-09"
    with pytest.raises(RuntimeError, match="stands still"):
        ud.gather(S, now + 2 * 86_400, float("inf"))


@pytest.mark.parametrize(("how", "at"), [("open", "2026-12-09 17:00:00"), ("close", "2026-12-10 11:00:00")])
@pytest.mark.parametrize("dues", [["2026-12-10"], ["2026-12-10", "2026-12-28"]])
def test_a_new_buy_on_the_day_old_lots_are_due(how: str, at: str, dues: list[str]) -> None:
    lots = [{"v": 4 + i, "sym": "A", "n": 500.0 / len(dues), "due": x} for i, x in enumerate(dues)]
    hold = {"A": {"qty": 500.0, "paid": 5000.0, "got": 0.0, "day": "2026-10-09", "stop": None, "entry": 10.0, "price": 10.0, "open": 10.0, "half": 0.004}}
    L = account(on=False, lots=lots, positions=hold, cash=95_000.0)
    for d, S in ((DAY, scan(report("A", 0.995, 1e8, how, at))), (NEXT, scan())):
        ud.play(L, S, {"A": bar(10), "TWM": bar(20)}, {}, 0.0, d)
        assert sum(x["n"] for x in L["lots"]) == pytest.approx(L["positions"]["A"]["qty"], abs=2)
    assert min(x["due"] for x in L["lots"]) > str(NEXT.date()) and {x["v"] for x in L["lots"]} >= {0, 1, 2, 3}  # the old lots are sold, the new are kept


def test_two_reports_of_one_company_are_one_buy() -> None:
    both = scan(report("A", 0.98, 1e8), report("A", 0.995, 1e8, "close", "2026-12-10 11:00:00"))
    assert [o["at"] for o in ud.plan(both, account(on=False), DAY) if "buy" in o] == ["open"]  # the later one does not undo the morning's order
    L = account(on=False, wait=[{"sym": "A", "g": 0.99, "mc": 1e8, "half": 0.004, "until": "2026-12-11"}])
    ud.play(L, scan(report("A", 0.995, 1e8, "close", "2026-12-10 11:00:00")), {"A": bar(10), "TWM": bar(20)}, {}, 0.0, DAY)
    assert len(L["lots"]) == 36 and sum(x["n"] for x in L["lots"]) == pytest.approx(L["positions"]["A"]["qty"])


def test_a_broken_list_of_the_day_does_not_hold_up_the_feed(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    w = World(monkeypatch, tmp_path)
    monkeypatch.setattr(ud, "CACHE", tmp_path / "desk")

    def refused(since: object, upto: object) -> list:
        raise RuntimeError("the SEC answered 403")

    monkeypatch.setattr(uf, "index_days", refused)
    w.tick("2026-12-09 23:00")
    ud.tick(ny("2026-12-09 23:00"))
    w.report("VRA", "2026-12-09 18:05:00", "2026-12-10")
    w.tick("2026-12-09 23:11")
    ud.tick(ny("2026-12-09 23:11"))
    S = ud.load()
    assert S["reports"][w.lab.events["VRA"]["report"]]["state"] == "scored" and "403" in S["error"] and S["asked"] == ny("2026-12-09 23:11")


def test_one_company_without_a_time_does_not_hold_up_the_list(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    World(monkeypatch, tmp_path)
    monkeypatch.setattr(ud, "CACHE", tmp_path / "desk")
    now = ny("2026-12-09 23:00")
    ff.save(copy.deepcopy(ff.EMPTY) | {"polled": now})
    monkeypatch.setattr(uf, "index_days", lambda since, upto: [DAY])
    monkeypatch.setattr(uf, "listed", lambda day: {"1": ["A"], "2": ["B"]})
    monkeypatch.setattr(uf, "day_index", lambda day, forms: [("10-Q", c, str(day), f"edgar/data/{c}/x-{c}.txt") for c in "12"])

    def accepted(F: dict, cik: str, day: str) -> pd.Timestamp:
        if cik == "1":
            raise RuntimeError("no time of acceptance")
        return pd.Timestamp("2026-12-09 16:30")

    monkeypatch.setattr(ff, "accepted", accepted)
    S = ud.load()
    ud.sweep(S, now, float("inf"))
    assert list(S["reports"]) == ["x-2"] and S["listed"] is None and S["asked"] == now  # the odd one is asked again in half an hour


def test_a_stock_that_stops_trading_counts_in_its_part(monkeypatch: pytest.MonkeyPatch) -> None:
    days = uf.sessions()[(uf.sessions() >= "2026-01-02") & (uf.sessions() <= "2026-12-18")]
    flat = pd.DataFrame({"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0, "prev": 10.0, "volume": 1e6, "div": 0.0, "split": 0.0}, index=days)
    flat["close"] += np.arange(len(days)) % 2  # it moves, so no deal: half the last price
    monkeypatch.setattr(ud.fd, "bars", lambda first, others, since, upto: {s: flat.loc[since: "2026-12-11" if s == "A" else upto] for s in (first, *others)})
    L = account(last="2026-12-09")
    ud.advance(L, scan(report("A", 0.995, 1e8)), ny("2026-12-18 18:00"))
    t = next(t for t in L["trades"] if t["sym"] == "A")
    assert t["part"] == "Drift" and t["ret_pct"] < -30 and not L["lots"] and "A" not in L["positions"]


def test_the_stop_rule_sells_everything_and_ends_the_account() -> None:
    L = account(on=False)
    ud.play(L, scan(report("A", 0.995, 1e8), report("B", 0.99, 5e9, "close", "2026-12-10 11:00:00")), {"A": bar(10), "B": bar(40), "TWM": bar(20)}, {}, 0.0, DAY)
    L["peak"] = 2e5
    rows = scan(report("C", 0.995, 1e8) | {"session": "2026-12-14"})
    for d in (NEXT, pd.Timestamp("2026-12-14")):
        ud.play(L, rows, {"A": bar(10), "B": bar(40), "C": bar(5), "TWM": bar(20)}, {}, 0.0, d)
    assert L["killed"] == str(NEXT.date()) and not L["positions"] and not L["lots"] and ud.sb.L_done(L)

"""Filing Drift on paper: the same facts, answers and picks as round 20's lab on real reports of December 2026, and the account's rules.
The fixture is made by scripts/research/round20/wire_filing_drift.py: seven reports with the SEC's and Yahoo's answers cut to what is read."""

from __future__ import annotations

import copy
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift as fd
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf

COLS = ["open", "high", "low", "close", "volume", "prev", "div", "split"]


class Lab:
    def __init__(self) -> None:
        with np.load(Path(__file__).parent / "fixtures/round20/filing_drift.npz") as z:
            self.z = dict(z)
        self.events = {e["sym"]: e for e in json.loads(gzip.decompress(self.z["meta"].tobytes()))}
        self.bars = {k[5:]: pd.DataFrame(self.z[k].astype(float), pd.DatetimeIndex(self.z[f"days_{k[5:]}"].astype("datetime64[D]").astype("datetime64[ns]")),
                                         COLS) for k in self.z if k.startswith("bars_")}

    def answer(self, kind: str, sym: str) -> bytes:
        return gzip.decompress(self.z[f"{kind}_{sym}"].tobytes())


@pytest.fixture(scope="module")
def lab() -> Lab:
    return Lab()


@pytest.fixture(scope="module")
def past() -> pd.DataFrame:
    keep, fd.CACHE = fd.CACHE, Path("/nonexistent-filing-drift")
    try:
        return fd.memory()[0]
    finally:
        fd.CACHE = keep


def live(lab: Lab, sym: str) -> tuple[dict[str, float], dict, float]:
    e, a = lab.events[sym], fd._at(lab.events[sym]["day"])
    data, filed = json.loads(lab.answer("facts", sym)), json.loads(lab.answer("filed", sym))["filings"]["recent"]
    m = fd.market(lab.bars[sym], lab.bars["IWM"], a)
    news = fd.notices([(t, i) for f, t, i in zip(filed["form"], filed["acceptanceDateTime"], filed["items"], strict=True) if f == "8-K"], m["over"], a)
    return fd.inputs(fd.accounts(data, e["report"], e["day"]), m, e["mc"], news, fd.insiders(e["buys"], e["mc"], a)), m, a


SYMS = ["VRA", "LAKE", "LOVE", "HOFT", "BUKS", "IMMR", "GENC"]


@pytest.mark.parametrize("sym", SYMS)
def test_same_facts_answers_and_score_as_the_lab(lab: Lab, past: pd.DataFrame, sym: str) -> None:
    e = lab.events[sym]
    x, m, a = live(lab, sym)
    names, win = [str(n) for n in lab.z["names"]], fd.window(past, a)
    want, got = lab.z[f"x_{sym}"].astype(float), np.array([x[n] for n in names])
    same = np.isclose(got, want, rtol=1e-3, atol=1e-6) | (np.isnan(got) & np.isnan(want))
    # not the same: 4.5% of the lab's 8-K times are hours late, and the SEC's numbers have items of the notes that its source left out,
    # such as the research spending of LOVE and BUKS
    odd = {n for n, s in zip(names, same, strict=True) if not s}
    assert len(odd) <= (10 if sym in ("LAKE", "LOVE", "BUKS") else 4), odd
    assert m["px"] == pytest.approx(e["px"], rel=1e-5) and fd.half(m["half"], e["mc"], {})[0] == pytest.approx(e["hs"], abs=1e-5)
    # with the lab's facts: the lab's 12 answers of both years, and its score
    facts = dict(zip(names, want, strict=True))
    assert fd.answers(facts, 2026) == pytest.approx(lab.z[f"answers_{sym}"], abs=1e-6)
    assert fd.answers(facts, 2027) == pytest.approx(lab.z[f"answers27_{sym}"], abs=1e-6)
    assert fd.rank(lab.z[f"answers_{sym}"], win)[1] == pytest.approx(e["score"], abs=1e-3)
    score = fd.rank(fd.answers(x, 2026), win)[1]
    assert score < 0.6 if sym in ("LOVE", "BUKS") else score == pytest.approx(e["score"], abs=0.02)


def evening(day: str, at: str = "22:45") -> float:
    return pd.Timestamp(f"{day} {at}", tz=uf.NY).timestamp()


@pytest.fixture
def desk(lab: Lab, monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """The real tick on December 2026, with the outside world out of the fixture and every file in a temporary folder."""
    clock, by = {"now": 0.0}, {e["cik"]: s for s, e in lab.events.items()}
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(fd, "CACHE", tmp_path / "cache")
    fd._evening.cache_clear()
    seed, state = fd.memory()
    (tmp_path / "cache").mkdir()
    seed.to_parquet(tmp_path / "cache/past.parquet", index=False)
    fd._save("state.json", state | {"through": "2026-12-09"})

    def get(path: str) -> bytes:
        if path.endswith(".txt"):
            return path.encode()
        return lab.answer("facts" if "companyfacts" in path else "filed", by[path[-15:-5]])

    def purchases(text: str) -> dict | None:  # the lab's table of purchases stands in for the files: all of them with the first one
        e = next(e for e in lab.events.values() if f"/{int(e['cik'])}/" in text)
        left = clock.setdefault(e["sym"], list(e["buys"]))
        return left.pop(0) if left else None

    def yahoo(names: list[str], since: pd.Timestamp) -> sb.Bars:
        last = pd.Timestamp(clock["now"], unit="s", tz="UTC").tz_convert(uf.NY).tz_localize(None)
        return {s: lab.bars[s].loc[since:last] for s in names if s in lab.bars}

    monkeypatch.setattr(uf, "_get", get)
    monkeypatch.setattr(uf, "purchases", purchases)
    monkeypatch.setattr(uf, "listed", lambda day: {c: [s] for c, s in by.items()})
    monkeypatch.setattr(uf, "index_days", lambda since, upto: [d.date() for d in pd.bdate_range(since, upto)[1:]])
    monkeypatch.setattr(uf, "day_index", lambda day, forms: [("10-Q", e["cik"], str(day), f"edgar/data/{int(e['cik'])}/{e['report']}.txt")
                                                             for e in lab.events.values() if e["day"] == str(day)])
    monkeypatch.setattr(sb, "yahoo", yahoo)
    monkeypatch.setattr(fd.ud, "quote", lambda s: {"bid": 5.97, "ask": 6.03, "quote_state": "REGULAR"} if s == "VRA" else {"bid": 5.0, "ask": 9.0, "quote_state": "REGULAR"})

    def tick(day: str, at: str = "22:45") -> dict:
        clock["now"] = evening(day, at)
        fd.tick(clock["now"])
        return bot._read(fd.BOOK.file, {})

    return tick


def test_the_real_tick_picks_buys_and_writes_down_the_spread(lab: Lab, desk) -> None:
    L = desk("2026-12-10")
    assert L["error"] is None and [o["sym"] for o in L["orders"]] == ["VRA"]  # of that evening's three reports, as in the lab
    assert L["orders"][0]["score"] == pytest.approx(lab.events["VRA"]["score"], abs=1e-3)
    assert L["orders"][0]["half"] == pytest.approx(lab.events["VRA"]["hsc"], abs=2e-4)
    assert len(pd.read_parquet(fd.CACHE / "past.parquet").query("day == '2026-12-10'")) == 6  # the lab's six: three of them read again
    L = desk("2026-12-11", "15:52")
    assert L["spreads"]["seen"] == {"VRA": {"bid": 5.97, "ask": 6.03, "quote_state": "REGULAR"}}
    L = desk("2026-12-11")
    p, px = L["positions"]["VRA"], lab.bars["VRA"].loc["2026-12-11", "close"]
    assert p["day"] == "2026-12-11" and p["spread_in"] == {"bid": 5.97, "ask": 6.03, "half": 0.005}
    assert p["paid"] == pytest.approx(p["qty"] * px * 1.005 * 1.0005) and 4990 < p["paid"] <= 5000
    assert L["orders"] == []  # HOFT: 0.991 in the lab, 0.980 with the right time of its notice
    L = desk("2026-12-14")
    assert [o["sym"] for o in L["orders"]] == ["IMMR"]
    cash = L["cash"]
    desk("2026-12-15", "15:55")  # a placeholder quote, 5 to 9 dollars, is not a spread
    L = desk("2026-12-15")
    q = L["positions"]["IMMR"]
    assert q["spread_in"] == fd.UNSEEN and q["paid"] == pytest.approx(q["qty"] * lab.bars["IMMR"].loc["2026-12-15", "close"] * (1 + q["half"]) * 1.0005)
    bill = lab.bars["^IRX"].loc["2026-12-14", "close"] / 100
    assert L["cash"] == pytest.approx(cash * (1 + bill / 252) - q["paid"])  # idle money earns the T-bill rate
    s = fd.status()
    assert (s["venue"], s["tier"], s["state"], s["fills"], s["spreads_seen"]) == ("us", "WIN", "running", 2, 1) and s["cost_a_side_pct"] == 0.55


def test_an_empty_or_partial_answer_leaves_the_account_alone(lab: Lab, desk, monkeypatch: pytest.MonkeyPatch) -> None:
    desk("2026-12-10")
    before = desk("2026-12-11")
    whole = sb.yahoo
    monkeypatch.setattr(sb, "yahoo", lambda names, since: {})
    L = desk("2026-12-14")  # the reading of the evening's reports fails first: the account is not touched at all
    assert L == before and "Yahoo" in fd.status()["error"]
    monkeypatch.setattr(sb, "yahoo", lambda names, since: {s: b for s, b in whole(names, since).items() if s != "SPY"})
    fd._save("wait.json", {"until": 0.0})
    L = desk("2026-12-14")
    assert "no SPY" in L["error"] and L["positions"] == before["positions"] and L["cash"] == before["cash"]
    monkeypatch.setattr(sb, "yahoo", whole)
    monkeypatch.setattr(uf, "day_index", lambda day, forms: [("10-Q", e["cik"], str(day), "edgar/data/1/0000000000-26-000001.txt") for e in lab.events.values()])
    fd._evening.cache_clear()
    past, state = fd.memory()
    fd._save("state.json", state | {"through": "2026-12-11"})
    fd._save("pending.json", {})
    with pytest.raises(RuntimeError, match="not in the SEC's data yet"):
        fd.collect(pd.Timestamp("2026-12-14"), float("inf"))
    assert len(fd._load("pending.json", {})["todo"]) == len(SYMS) and len(fd.memory()[0]) == len(past)


def account(**changes) -> dict:
    return copy.deepcopy(fd.BLANK) | {"since": 1.0, "cash": 1e5, "equity": 1e5, "peak": 1e5, "last": "2026-11-09"} | changes


def bar(close: float, volume: float = 1000.0) -> pd.Series:
    return pd.Series({"open": close, "high": close, "low": close, "close": close, "volume": volume, "prev": close, "div": 0.0, "split": 0.0})


def buy(sym: str, score: float) -> dict:
    return {"sym": sym, "at": "close", "buy": 0.05, "slots": 20, "score": score, "half": 0.01, "why": "x"}


def test_a_stock_that_does_not_trade_is_tried_three_times_and_a_full_book_buys_nothing() -> None:
    L = account(orders=[buy("A", 0.99), buy("B", 0.985)])
    for day, tries in (("2026-11-10", 2), ("2026-11-11", 3), ("2026-11-12", None)):
        fd.play(fd.BOOK, L, {"A": bar(10, 0), "B": bar(10)}, 0.0, day)
        assert [o["try"] for o in L["orders"]] == ([tries] if tries else []) and list(L["positions"]) == ["B"]
    held = {f"H{i}": copy.deepcopy(L["positions"]["B"]) | {"weight": 0.05} for i in range(19)}
    L = account(positions=held, orders=[buy("C", 0.99), buy("D", 0.985)])
    fd.play(fd.BOOK, L, {s: bar(10) for s in (*held, "C", "D")}, 0.0, "2026-11-10")
    assert "C" in L["positions"] and "D" not in L["positions"] and L["orders"] == []


def test_a_holding_is_sold_at_the_close_21_sessions_later(monkeypatch: pytest.MonkeyPatch) -> None:
    L = account(orders=[buy("A", 0.99)])
    fd.play(fd.BOOK, L, {"A": bar(10)}, 0.0, "2026-11-10")
    s, i = uf.sessions(), fd._at("2026-11-10")
    monkeypatch.setattr(fd, "memory", lambda: (None, {"through": "2026-12-31", "picks": [{"sym": "A", "entry": str(s[i + 5].date()), "score": 1, "half": 0, "why": ""}]}))
    assert fd.decide(s[i + 4], L) == [] and fd.decide(s[i + 19], L) == []  # a held stock is not bought again
    assert [(o["sym"], o["sell"], o["at"]) for o in fd.decide(s[i + 20], L)] == [("A", 1.0, "close")]


def test_a_stock_that_no_longer_trades_is_booked_at_the_last_price_only_after_a_deal() -> None:
    for closes, share in (([10.0, 10.01, 10.0, 10.0, 10.01, 10.0], 1.0), ([14, 9, 12, 8, 11, 10.0], 0.5)):
        L = account(orders=[buy("A", 0.99)])
        fd.play(fd.BOOK, L, {"A": bar(10)}, 0.0, "2026-11-10")
        L["positions"]["A"]["closes"], paid, cash = closes, L["positions"]["A"]["qty"] * 10, L["cash"]
        fd.drop(L, "A", "2026-11-17")
        assert L["cash"] == pytest.approx(cash + paid * share) == L["equity"] and not L["positions"] and "by hand" in L["trades"][0]["why"]


def test_orders_stop_before_an_early_close_and_a_lost_day_is_asked_again(lab: Lab, monkeypatch: pytest.MonkeyPatch) -> None:
    assert fd.deadline(pd.Timestamp("2026-12-23")) == evening("2026-12-24", "12:45") and fd.deadline(pd.Timestamp("2026-12-24")) == evening("2026-12-28", "15:45")
    lost, asked = pd.Timestamp("2026-12-22"), []

    def yahoo(names: list[str], since: pd.Timestamp) -> sb.Bars:  # like stock_book: rebuilt only when nobody has the day
        asked.append(sorted(names))
        return {s: lab.bars[s] if s == "VRA" or "VRA" not in names else lab.bars[s].drop(lost, errors="ignore") for s in names}

    monkeypatch.setattr(sb, "yahoo", yahoo)
    got = fd.bars("IWM", ["VRA", "LAKE"], pd.Timestamp("2026-12-01"), lost)
    assert asked == [["IWM", "LAKE", "VRA"], ["IWM", "LAKE"]] and all(lost in b.index for b in got.values())

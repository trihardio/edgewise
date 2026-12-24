"""Filing Drift at the first auction: the clock, the scan on real reports of December 2026, and the two accounts.
The reports are the fixture of the live book's own test (seven filings with the SEC's and Yahoo's answers)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_filing_drift import Lab, bar

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift as fd
from lemma.forwardtest import filing_drift_fast as ff
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf


def ny(text: str) -> float:
    return pd.Timestamp(text, tz=uf.NY).timestamp()


@pytest.mark.parametrize(("accepted", "session", "how"), [
    ("2026-12-10 08:59", "2026-12-10", "open"), ("2026-12-10 09:00", "2026-12-10", "open"), ("2026-12-10 09:01", "2026-12-10", "close"),
    ("2026-12-10 15:24", "2026-12-10", "close"), ("2026-12-10 15:25", "2026-12-11", "open"), ("2026-12-11 18:00", "2026-12-14", "open"),
    ("2026-12-24 12:24", "2026-12-24", "close"), ("2026-12-24 12:25", "2026-12-28", "open"), ("2026-12-26 10:00", "2026-12-28", "open")])
def test_the_first_auction_half_an_hour_after_the_report(accepted: str, session: str, how: str) -> None:
    assert ff.fill(pd.Timestamp(accepted)) == (pd.Timestamp(session), how)


def test_a_year_without_a_pick_stops() -> None:
    assert ff.need(2026) == ff.need(2027) == {"share": 1.0, "when": "trail126"}
    with pytest.raises(RuntimeError, match="picked for 2028"):
        ff.need(2028)


class World:
    """The outside world on December 2026: the fixture's reports with a chosen second of acceptance, every file in a temporary folder."""

    def __init__(self, mp: pytest.MonkeyPatch, tmp: Path) -> None:
        self.lab, self.now, self.items, self.asked = Lab(), 0.0, [], []
        self.by = {e["cik"]: s for s, e in self.lab.events.items()}
        self.late: set[str] = set()
        mp.setattr(bot, "DIR", tmp / "bot")
        mp.setattr(bot, "settings", lambda market="crypto": {"running": True})
        mp.setattr(bot, "lid_closed", lambda: False)
        mp.setattr(fd, "CACHE", tmp / "live")
        mp.setattr(ff, "CACHE", tmp / "fast")
        ff._kept.clear()
        seed, state = fd.memory()
        (tmp / "live").mkdir()
        seed.to_parquet(tmp / "live/past.parquet", index=False)
        self.state = state | {"through": "2026-12-09"}
        fd._save("state.json", self.state)
        mp.setattr(uf, "_get", self.get)
        mp.setattr(uf, "purchases", lambda text: None)
        mp.setattr(uf, "listed", lambda day: {c: [s] for c, s in self.by.items()})
        mp.setattr(sb, "yahoo", self.yahoo)
        mp.setattr(ff.ud, "quote", lambda s: {"bid": 5.97, "ask": 6.03, "quote_state": "REGULAR"})

    def report(self, sym: str, accepted: str, filed: str) -> None:
        e = self.lab.events[sym]
        self.items.append(("10-Q", e["cik"], e["report"], accepted, filed))

    def get(self, path: str) -> bytes:
        self.asked.append(path)
        if path == ff.FEED:
            rows = [*self.items, *[("8-K", "1", f"x{i}", "2026-12-01 10:00:00", "2026-12-01") for i in range(120)]]
            return ("<rss>" + "".join(
                f'<item><e:xbrlFiling xmlns:e="{ff.NS[1:-1]}"><e:formType>{form}</e:formType><e:cikNumber>{cik}</e:cikNumber>'
                f"<e:accessionNumber>{accn}</e:accessionNumber><e:acceptanceDatetime>{pd.Timestamp(at):%Y%m%d%H%M%S}</e:acceptanceDatetime>"
                f"<e:filingDate>{pd.Timestamp(filed):%m/%d/%Y}</e:filingDate></e:xbrlFiling></item>" for form, cik, accn, at, filed in rows) + "</rss>").encode()
        if not path.endswith(".json"):
            return b""
        sym = self.by[path[-15:-5]]
        if "companyfacts" in path:
            return b"{}" if sym in self.late else self.lab.answer("facts", sym)
        return self.lab.answer("filed", sym)

    def yahoo(self, names: list[str], since: pd.Timestamp) -> sb.Bars:
        last = pd.Timestamp(self.now, unit="s", tz="UTC").tz_convert(uf.NY).tz_localize(None)
        got = {s: self.lab.bars[s].loc[since:last] for s in names if s in self.lab.bars}
        if "SPY" in got:  # the fixture has SPY from December only; the hedge needs half a year
            spy = self.lab.bars["SPY"].reindex(self.lab.bars["IWM"].index).ffill().bfill().assign(div=0.0, split=0.0)
            got["SPY"] = spy.assign(prev=spy["close"].shift(1).bfill()).loc[:last]
        return got

    def tick(self, when: str) -> tuple[dict, dict, dict]:
        self.now = ny(when)
        ff.tick(self.now)
        return ff.load(), bot._read(ff.PLAIN.file, {}), bot._read(ff.HEDGED.file, {})


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    return World(monkeypatch, tmp_path)


def test_a_report_of_the_evening_is_bought_at_the_real_open(world: World) -> None:
    world.tick("2026-12-09 23:00")
    world.report("VRA", "2026-12-09 18:05:00", "2026-12-10")  # as the SEC dates it: the next business day
    S, L, H = world.tick("2026-12-09 23:11")
    e, bars = world.lab.events["VRA"], world.lab.bars["VRA"]
    assert S["error"] is None and S["missed"] == [] and [(p["sym"], p["session"], p["at"]) for p in S["picks"]] == [("VRA", "2026-12-10", "open")]
    assert S["reports"][e["report"]]["score"] > fd.CUT and L["orders"][0]["at"] == "open" and L["orders"] == H["orders"] and not L["positions"]
    assert ff.prices(pd.Timestamp("2026-12-09"), [])["VRA"].index[-1] == pd.Timestamp("2026-12-09")  # no price of the day it buys
    S, L, _ = world.tick("2026-12-10 09:32")
    assert S["quotes"]["2026-12-10"]["open"]["VRA"]["ask"] == 6.03 and not L["positions"]
    _, L, H = world.tick("2026-12-10 17:45")
    p, px = L["positions"]["VRA"], bars.loc["2026-12-10", "open"]
    assert (p["day"], p["at"], p["open"]) == ("2026-12-10", "open", pytest.approx(px)) and p["quote"]["bid"] == 5.97 and p["spread_in"]["half"] == 0.005
    assert p["paid"] == pytest.approx(p["qty"] * px * 1.005 * 1.0005) and H["positions"]["VRA"]["qty"] == p["qty"]
    assert H["hedge"]["for"] == "2026-12-11" and H["short"]["value"] == 0 and L["hedge"] is None
    s = ff.status()
    assert [x["state"] for x in s] == ["running", "running"] and s[0]["opens_seen"] == 1 and s[0]["open_half_pct"][0] == 0.5
    json.dumps(s)


def test_the_live_books_evening_picks_are_used_and_not_read_again(world: World) -> None:
    world.report("VRA", "2026-12-10 16:20:00", "2026-12-10")
    world.report("LAKE", "2026-12-10 08:00:00", "2026-12-10")
    world.tick("2026-12-10 21:00")
    pick = {"sym": "VRA", "cik": world.lab.events["VRA"]["cik"], "entry": "2026-12-11", "score": 0.99, "half": 0.01, "why": "x"}
    fd._save("state.json", world.state | {"through": "2026-12-10", "picks": [pick, pick | {"sym": "LAKE", "cik": world.lab.events["LAKE"]["cik"]}]})
    world.asked.clear()
    S, L, _ = world.tick("2026-12-10 22:45")
    assert [(o["sym"], o["at"]) for o in L["orders"]] == [("VRA", "open")] and world.asked == [ff.FEED]
    assert [m["what"] for m in S["missed"]] == ["LAKE"]  # its auction was before the scan began: never bought afterwards
    _, L, _ = world.tick("2026-12-11 17:45")
    assert L["positions"]["VRA"]["open"] == pytest.approx(world.lab.bars["VRA"].loc["2026-12-11", "open"])


def test_a_decision_after_the_auction_is_never_filled(world: World) -> None:
    world.tick("2026-12-09 23:00")
    world.report("VRA", "2026-12-09 18:05:00", "2026-12-10")
    world.late.add("VRA")  # the figures are not in the SEC's data
    S, L, _ = world.tick("2026-12-09 23:11")
    assert S["picks"] == [] and L["orders"] == [] and "figures" in S["reports"][world.lab.events["VRA"]["report"]]["why"]
    world.late.clear()
    S, L, _ = world.tick("2026-12-10 09:29")
    assert S["picks"] == [] and S["missed"][-1]["what"] == "VRA"
    late = {"sym": "VRA", "session": "2026-12-10", "at": "open", "score": 0.99, "half": 0.01, "why": "x", "accepted": "x", "made": ny("2026-12-10 09:29")}
    day = pd.Timestamp("2026-12-10")
    assert ff.orders({"picks": [late]}, L, day) == [] and len(ff.orders({"picks": [late | {"made": ny("2026-12-10 09:27")}]}, L, day)) == 1


def test_a_refused_feed_or_missing_bars_leave_the_accounts_alone(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    _, before, _ = world.tick("2026-12-10 12:00")
    monkeypatch.setattr(uf, "_get", lambda path: b"<rss></rss>")
    monkeypatch.setattr(sb, "yahoo", lambda names, since: {})
    S, L, _ = world.tick("2026-12-10 17:45")
    assert "only 0 filings" in S["error"] and "no SPY" in L["error"] and L["checked"] == before["checked"] and L["equity"] == before["equity"]
    assert "no SPY" in ff.status()[0]["error"]


def test_a_hole_between_two_readings_of_the_feed_is_written_down(world: World) -> None:
    world.tick("2026-12-10 12:00")
    S = ff.load() | {"newest": "20261130100000"}
    ff.read_feed(S, ny("2026-12-10 12:30"))
    assert S["gaps"] == [["20261130100000", "20261201100000"]]


def frames(**names: list[pd.Series]) -> sb.Bars:
    first = uf.sessions().searchsorted(pd.Timestamp("2026-11-10"))
    days = uf.sessions()[first:first + len(next(iter(names.values())))]
    return {s: pd.DataFrame(rows).set_axis(days) for s, rows in names.items()} | {
        "^IRX": pd.DataFrame({"close": 0.0}, index=days.insert(0, pd.Timestamp("2026-11-09")))}


def account(**changes) -> dict:
    return copy.deepcopy(ff.BLANK) | {"since": 1.0, "cash": 1e5, "equity": 1e5, "peak": 1e5, "last": "2026-11-09", "checked": "2026-11-09"} | changes


def test_no_print_no_fill_then_the_next_close_up_to_three_sessions_later() -> None:
    pick = {"sym": "A", "session": "2026-11-10", "at": "open", "score": 0.99, "half": 0.01, "why": "x", "accepted": "x", "made": 2.0}
    S, dead, trades = copy.deepcopy(ff.EMPTY) | {"picks": [pick]}, bar(10, 0), bar(11)
    trades["open"] = 5.0
    L, F = account(), frames(A=[dead, dead, dead, trades])
    for d in F["A"].index[:3]:
        ff.play(ff.PLAIN, L, S, F, d)
        assert not L["positions"] and len(L["wait"]) == 1
    ff.play(ff.PLAIN, L, S, F, F["A"].index[3])
    assert L["positions"]["A"]["open"] == 11 and not L["wait"]  # that day's close, not its open
    L, F = account(), frames(A=[dead] * 4 + [trades])
    for d in F["A"].index:
        ff.play(ff.PLAIN, L, S, F, d)
    assert not L["positions"] and not L["wait"]


def test_the_short_changes_at_the_open_after_the_decision() -> None:
    assert 0.011 <= fd.IWM_LOAN <= 0.018  # measured in round 22; 0.3% was a guess
    day = {"high": 100.0, "low": 90.0, "volume": 1.0, "split": 0.0}
    F = frames(IWM=[pd.Series(day | {"open": 100.0, "close": 90.0, "prev": 95.0, "div": 0.0}),
                    pd.Series(day | {"open": 99.0, "close": 99.0, "prev": 90.0, "div": 0.9})])
    S, (one, two) = copy.deepcopy(ff.EMPTY), F["IWM"].index
    L = account(hedge={"for": str(one.date()), "to": 0.5, "made": 2.0})
    ff.play(ff.HEDGED, L, S, F, one)
    gain = 50_000 * 0.10 - 50_000 * ff.FEE - 50_000 * fd.IWM_LOAN / 252  # nothing of the move from 95 to 100 before the open
    assert L["equity"] == pytest.approx(1e5 + gain) and L["short"]["value"] == pytest.approx(45_000)
    before = L["equity"]
    ff.play(ff.HEDGED, L, S, F, two)  # no decision for this day: the short stays, loses the rise and pays the dividend
    assert L["equity"] == pytest.approx(before - 4500 - 450 - 49_500 * fd.IWM_LOAN / 252) and L["short"]["value"] == pytest.approx(49_500)
    L["hedge"] = {"for": str(two.date()), "to": 0.0, "made": ny(f"{two.date()} 09:29")}
    ff.short(L, F["IWM"].loc[two], str(two.date()))
    assert L["short"]["value"] > 0  # decided after the open: not done


def test_the_hedge_compares_growth_over_the_picked_number_of_sessions() -> None:
    days = pd.bdate_range("2026-01-01", periods=130)

    def grow(rate: float) -> pd.DataFrame:
        x = 100 * (1 + rate) ** np.arange(130.0)
        return pd.DataFrame({"close": x, "prev": np.r_[np.nan, x[:-1]], "div": 0.0}, index=days)

    slow, fast = grow(0.001), grow(0.002)
    assert ff.behind({"IWM": slow, "SPY": fast}, "trail126") and not ff.behind({"IWM": fast, "SPY": slow}, "trail126")
    with pytest.raises(RuntimeError, match="missing"):
        ff.behind({"IWM": slow.iloc[:100], "SPY": fast}, "trail126")
    with pytest.raises(RuntimeError, match="not built"):
        ff.behind({"IWM": slow, "SPY": fast}, "<200d")


def test_a_holding_leaves_at_the_close_21_sessions_later_and_the_stop_rule_sells_all() -> None:
    L, ends = account(positions={"A": {"qty": 1.0, "day": "2026-11-10", "price": 10.0, "half": 0.01}}), uf.after("2026-11-10", 21)
    assert ff.orders(ff.EMPTY, L, uf.sessions()[uf.sessions().searchsorted(ends) - 1]) == []
    assert ff.orders(ff.EMPTY, L, ends) == [{"sym": "A", "at": "close", "sell": 1.0, "why": "21 sessions are over"}]
    assert ff.orders(ff.EMPTY, L | {"killed": "2026-11-11"}, pd.Timestamp("2026-11-12"))[0]["why"] == "stop rule"

"""Filing Drift, fresh news only: the age of the results behind a pick, and the account beside the two that already run."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pandas as pd
import pytest
from test_filing_drift import bar
from test_filing_drift_fast import World, account, frames, ny

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift as fd
from lemma.forwardtest import filing_drift_fast as ff
from lemma.forwardtest import filing_drift_fresh as fresh

PICK = {"sym": "VRA", "cik": "1", "session": "2026-12-10", "at": "open", "score": 0.99, "half": 0.01, "why": "x", "accepted": "2026-12-09 18:05:00", "made": 2.0}


def told(monkeypatch: pytest.MonkeyPatch, *notices: tuple[str, str]) -> None:
    monkeypatch.setattr(fd, "company", lambda cik: {"notices": list(notices), "insiders": []})


@pytest.mark.parametrize(("when", "items", "age", "buy", "until"), [
    ("2026-12-10T13:00:00.000Z", "2.02,9.01", 0, True, "2026-12-14"),   # 8:00 in New York, before the open it buys at
    ("2026-12-09T21:05:00.000Z", "2.02,9.01", 0, True, "2026-12-14"),   # the evening before
    ("2026-12-08T02:30:00.000Z", "2.02", 2, True, "2026-12-10"),        # 21:30 on the 7th in New York, not the 8th
    ("2026-12-07T13:00:00.000Z", "2.02", 3, False, "2026-12-09"),       # three sessions: old
    ("2026-09-10T12:00:00.000Z", "2.02", None, True, None),             # 64 sessions: the quarter before
    ("2026-12-01T13:00:00.000Z", "8.01", None, True, None),             # not the results
    ("2026-12-10T15:00:00.000Z", "2.02", None, True, None)])            # after the auction: not known yet
def test_the_age_of_the_results(monkeypatch: pytest.MonkeyPatch, when: str, items: str, age: int | None, buy: bool, until: str | None) -> None:
    told(monkeypatch, (when, items))
    n = fresh.news(PICK)
    assert (n["age"], n["buy"], n.get("until")) == (age, buy, until)


def test_a_buy_that_waits_is_dropped_once_the_news_is_old(monkeypatch: pytest.MonkeyPatch) -> None:
    told(monkeypatch, ("2026-11-09T13:00:00.000Z", "2.02"))  # one session old at the first auction, on 10 November
    pick = PICK | {"sym": "A", "session": "2026-11-10", "accepted": "x"}
    S, K = copy.deepcopy(ff.EMPTY) | {"picks": [pick]}, copy.deepcopy(ff.EMPTY) | {"news": {}}
    fresh.read(K, S, 1.0, ny("2026-11-09 20:00"))
    dead, trades = bar(10, 0), bar(11)
    for prints, bought in ((1, True), (2, False)):  # a trade on the 11th, two sessions old, is taken; one on the 12th is not
        F, L = frames(A=[dead] * prints + [trades], IWM=[bar(100)] * (prints + 1)), account()
        for d in F["A"].index:
            ff.play(fresh.BOOK, L, fresh.mine(S, K), F, d)
        assert ("A" in L["positions"]) == bought and not L["wait"]
        L = account()  # the running accounts take it on either day
        for d in F["A"].index:
            ff.play(ff.HEDGED, L, S, F, d)
        assert "A" in L["positions"]


def test_a_date_not_read_before_the_auction_is_never_bought(monkeypatch: pytest.MonkeyPatch) -> None:
    told(monkeypatch)
    S, K = {"picks": [PICK, PICK | {"sym": "OLD", "made": 0.5}]}, copy.deepcopy(ff.EMPTY) | {"news": {}}
    fresh.read(K, S, 1.0, ny("2026-12-10 09:28"))
    assert fresh.mine(S, K)["picks"] == [] and [m["what"] for m in K["missed"]] == ["VRA"]


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> World:
    monkeypatch.setattr(fresh, "CACHE", tmp_path / "fresh")
    return World(monkeypatch, tmp_path)


def both(world: World, when: str) -> tuple[dict, dict, dict]:
    _, _, hedged = world.tick(when)
    fresh.tick(world.now)
    return hedged, bot._read(fresh.BOOK.file, {}), fresh.load()


def test_fresh_news_is_bought_like_the_hedged_account_and_old_news_is_not(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    alone = world.tick("2026-12-09 23:00")
    fresh.tick(world.now)
    assert world.tick("2026-12-09 23:00") == alone  # the accounts that run do not notice the new one
    world.report("VRA", "2026-12-09 18:05:00", "2026-12-10")
    company, at = fd.company, {"VRA": "2026-12-09T21:05:00.000Z"}
    monkeypatch.setattr(fd, "company", lambda cik: company(cik) | {"notices": [(at["VRA"], "2.02,9.01")]})
    H, L, K = both(world, "2026-12-09 23:11")
    assert [{k: v for k, v in o.items() if k != "until"} for o in L["orders"]] == H["orders"] and K["news"]["VRA|2026-12-09 18:05:00"]["age"] == 0
    both(world, "2026-12-10 09:32")
    H, L, K = both(world, "2026-12-10 17:45")
    assert L["positions"] == H["positions"] and L["equity"] == H["equity"] and L["hedge"] == H["hedge"] and K["quotes"]["2026-12-10"]["open"]["VRA"]["ask"] == 6.03
    s = fresh.status()[0]
    assert (s["rule"], s["state"], s["error"], s["halt_pct"], s["news"][0]["sym"]) == ("us-filing-drift-fresh-hedged", "running", None, 15, "VRA")
    json.dumps(s)


def test_the_same_report_with_old_results_is_left_out(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    both(world, "2026-12-09 23:00")
    world.report("VRA", "2026-12-09 18:05:00", "2026-12-10")
    company = fd.company
    monkeypatch.setattr(fd, "company", lambda cik: company(cik) | {"notices": [("2026-12-03T21:05:00.000Z", "2.02,9.01")]})
    H, L, K = both(world, "2026-12-09 23:11")
    assert [o["sym"] for o in H["orders"]] == ["VRA"] and L["orders"] == [] and K["news"]["VRA|2026-12-09 18:05:00"]["age"] == 4
    H, L, _ = both(world, "2026-12-10 17:45")
    assert "VRA" in H["positions"] and L["positions"] == {} and L["equity"] > 99_999


def test_a_refused_list_is_asked_again_and_the_account_goes_on(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    both(world, "2026-12-09 23:00")
    world.report("VRA", "2026-12-09 18:05:00", "2026-12-10")
    world.tick("2026-12-09 23:11")
    company = fd.company

    def refuse(cik: str) -> dict:
        raise RuntimeError("the SEC said no")

    monkeypatch.setattr(fd, "company", refuse)
    _, L, K = both(world, "2026-12-09 23:12")
    assert "said no" in K["error"] and "said no" in fresh.status()[0]["error"] and L["orders"] == [] and L["error"] is None
    monkeypatch.setattr(fd, "company", company)
    _, L, K = both(world, "2026-12-09 23:18")
    assert K["error"] is None and len(K["news"]) == 1
    fresh.tick(ny("2026-12-14 12:00"))  # the scan has not run since
    assert "stands still" in fresh.status()[0]["error"]


def test_the_accounts_that_run_keep_their_names_and_stops() -> None:
    assert [(b.rule, b.file, b.halt_pct) for b in ff.BOOKS] == [("us-filing-drift-fast", "us_filing_drift_fast.json", 40),
                                                               ("us-filing-drift-fast-hedged", "us_filing_drift_fast_hedged.json", 25)]
    assert pd.Timestamp(PICK["session"]) in fd.uf.sessions() and fresh.BOOK.file not in {b.file for b in ff.BOOKS}

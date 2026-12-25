"""Pass and drop rules of the paper accounts (forwardtest/paper_rules.py): each state, on days made up here."""

from datetime import UTC, datetime

import pandas as pd
import pytest

from lemma.forwardtest import books, bot, paper_rules

LINES = [("2027-03-31", -9.0, 19.0), ("2027-06-30", -8.0, 20.0), ("2027-12-31", 5.0, 5.0)]
RULE = {"ledger": "x", "planned_pct": 16.0, "fall_pct": 20.0, "less_bills": False, "needs": {}, "luck_passes_pct": 11.0, "years_alone": 7.0,
        "checks": [{"day": d, "ends_pct": e, "keeps_pct": k} for d, e, k in LINES]}
START = datetime(2026, 12, 25, 1, tzinfo=UTC).timestamp()


@pytest.fixture
def ask(monkeypatch):
    def go(on: str, ret: float, rule: dict | None = None, turn: tuple[str, float] | None = None, trades: list | None = None, **status):
        monkeypatch.setattr(paper_rules, "rules", lambda: {"a": RULE | (rule or {})})
        days = [{"day": str(d.date()), "ret_pct": turn[1] if turn and str(d.date()) >= turn[0] else ret} for d in pd.date_range("2026-12-25", on)]
        monkeypatch.setattr(bot, "_read", lambda *_: {"days": days, "trades": trades or []})
        s = {"rule": "a", "venue": "crypto", "state": "running", "error": None, "since": START, "days": days[-90:], "max_drawdown_pct": 1.0} | status
        return paper_rules.view(s, datetime.fromisoformat(on + "T12:00+00:00"))
    return go


def test_too_early_on_plan_below_and_ended(ask, monkeypatch):
    assert ask("2026-12-30", -1.0)["state"] == "early"  # six days say nothing, however bad
    assert ask("2027-01-20", 0.1)["state"] == "on_plan"
    low = ask("2027-01-20", -0.5)
    assert low["state"] == "below" and low["result_pct"] == -13.5 and low["checks"][0]["verdict"] is None  # the check itself has not come
    assert ask("2026-12-30", 0.0, max_drawdown_pct=20.0)["why"] == "fall"
    assert ask("2026-12-30", 0.0, state="killed")["state"] == "ended"
    assert ask("2026-12-30", 0.0, error=f"{bot.BROKEN}: x") is None
    monkeypatch.setattr(paper_rules, "rules", dict)
    assert paper_rules.view({"rule": "new", "error": None}) is None


def test_the_first_check_that_decides_stands(ask):
    assert ask("2027-04-01", -0.1)["checks"][0]["verdict"] is None  # a day later New York is not written yet
    back = ask("2027-09-01", -0.1, turn=("2027-04-01", 0.5))  # it ended in March and rose after that: still ended, and March is out of the 90 days
    assert (back["state"], back["why"], back["checks"][0]["verdict"], back["checks"][1]["verdict"]) == ("ended", "check", "ended", None)
    kept = ask("2027-09-01", 0.2, turn=("2027-04-01", 0.0))
    assert kept["checks"][0]["verdict"] == "kept" and kept["state"] == "on_plan"
    between = ask("2027-07-05", 0.0)
    assert [c["verdict"] for c in between["checks"]] == ["open", "open", None] and between["state"] == "on_plan"
    assert between["line_pct"] == -7.6 and ask("2027-10-01", -0.01)["state"] == "below"  # the line climbs from -8 in June to 5 in December
    assert ask("2028-01-05", 0.0)["state"] == "ended"  # the last check leaves nothing open


def test_a_check_waits_for_enough_trades_and_weekends(ask):
    sold = [{"closed": datetime(2027, 2, 1 + i, tzinfo=UTC).timestamp()} for i in range(3)] + [{"day": "2027-05-02"}, {"closed": "2027-05-03"}]
    few = ask("2027-04-05", -0.2, {"needs": {"trades": 5}}, trades=sold[:3], closed=3)
    assert few["state"] == "early" and few["enough"]["trades"] == [3, 5] and [c["verdict"] for c in few["checks"]] == ["early", None, None]
    late = ask("2027-07-05", -0.2, {"needs": {"trades": 5}}, trades=sold, closed=5)
    assert [c["verdict"] for c in late["checks"]] == ["early", "ended", None]  # three trades in March judged nothing
    weekends = ask("2027-04-05", -0.2, {"needs": {"weekends": 26}})
    assert weekends["state"] == "early" and weekends["enough"]["weekends"] == [14, 26]


def test_the_market_and_bills_come_off(ask, monkeypatch):
    rule = {"market": "SPY", "beta": 0.5, "less_bills": True}
    monkeypatch.setattr(paper_rules, "moves", dict)
    assert ask("2027-01-20", 0.1, rule)["state"] == "waiting"
    week = pd.bdate_range("2026-12-24", "2027-01-20")
    monkeypatch.setattr(paper_rules, "moves", lambda: {"SPY": pd.Series(0.2, week), "bills": pd.Series(0.01, week)})
    got = ask("2027-01-20", 0.1, rule)  # 27 days x 0.1, 19 sessions x 0.2, 27 days of bills, weekends too
    assert got["result_pct"] == pytest.approx(2.7 - 0.27 - 0.5 * (3.8 - 0.27), abs=0.01)


def test_half_the_days_are_not_judged(ask, monkeypatch):
    rule = {"market": "SPY", "beta": 2.0}
    feed = pd.Series(0.2, pd.bdate_range("2026-12-24", "2027-04-05"))
    monkeypatch.setattr(paper_rules, "moves", lambda: {"SPY": feed[:"2027-02-15"]})  # Yahoo stopped answering: the old closes stay
    assert ask("2027-04-05", 0.1, rule)["state"] == "waiting"
    monkeypatch.setattr(paper_rules, "moves", lambda: {"SPY": feed})
    assert ask("2027-04-05", 0.1, rule)["checks"][0]["verdict"] == "ended"
    short = [{"day": str(d.date()), "ret_pct": -0.5} for d in pd.date_range("2026-12-25", "2027-01-20")]
    monkeypatch.setattr(paper_rules, "rules", lambda: {"a": RULE})
    monkeypatch.setattr(bot, "_read", lambda *_: {"days": short})
    s = {"rule": "a", "venue": "crypto", "state": "running", "error": None, "since": START, "days": short, "max_drawdown_pct": 13.0}
    got = paper_rules.view(s, datetime(2027, 4, 5, tzinfo=UTC))  # the Mac was off from 21 January: its result then is not its March result
    assert got["state"] == "waiting" and got["checks"][0]["verdict"] is None


def test_the_rules_belong_to_accounts_that_exist():
    assert set(paper_rules.rules()) <= set(books.catalog())
    for r in paper_rules.rules().values():
        assert r["fall_pct"] > 0 and len(r["checks"]) == 3 and all(c["ends_pct"] <= c["keeps_pct"] for c in r["checks"])
        assert set(r["needs"]) <= {"trades", "weekends"} and set(filter(None, [r.get("market")])) <= set(paper_rules.SOURCE)


def test_every_account_of_round_23_has_rules_and_starts_early():
    new = [k for k, b in books.catalog().items() if b["round"] == 23]
    assert new and set(new) <= set(paper_rules.rules())
    for k in new:
        r = paper_rules.rules()[k]
        assert 0 < r["planned_pct"] < 25 and r["checks"][0]["ends_pct"] < 0 < r["checks"][0]["keeps_pct"] and r["note"]
        s = {"rule": k, "venue": "us", "state": "running", "error": None, "since": START, "days": [], "max_drawdown_pct": 0.0}
        assert paper_rules.view(s, datetime(2026, 12, 26, tzinfo=UTC))["state"] == "early"

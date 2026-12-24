"""What round 22 put on the screens: price floors (brief/floors.py), the do-not-hold list of small US companies (data/do_not_hold.py),
green days (forwardtest/green_days.py) and the dated commodity list."""

import json
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma.brief import floors
from lemma.data import do_not_hold
from lemma.forwardtest import green_days


def _closes(n: int = 900, seed: int = 1) -> pd.Series:
    r = np.random.default_rng(seed).normal(0, 0.02, n)
    return pd.Series(100 * np.exp(np.cumsum(r)), pd.bdate_range("2023-01-02", periods=n))


def test_floor_is_the_reviewed_sum():
    c = _closes()
    got = floors.view(c, "^GSPC")
    q = floors.table()["floors"]["^GSPC"]["20"]
    r2 = np.log(c / c.shift(1)) ** 2
    fast = r2.ewm(halflife=10, min_periods=60, ignore_na=True).mean().iloc[-1] ** 0.5
    assert q["swing"] == "fast" and got["rows"][2]["low"] == pytest.approx(c.iloc[-1] * np.exp(q["lo"] * fast * 20**0.5))
    assert [r["label"] for r in got["rows"]] == ["1 day", "1 week", "1 month"]
    assert all(r["pct"] < 0 and r["when_wrong"] < 0 and r["held"] >= 98 for r in got["rows"])


def test_a_broken_promise_gives_no_floor():
    got = floors.of_coin("BTC", _closes())
    assert [r["label"] for r in got["rows"]] == ["1 day", "1 week"]
    assert got["broke"] == [{"label": "1 month", "held": 94.7}]


@pytest.mark.parametrize("got", [
    lambda c: floors.of_coin("NOSUCHCOIN", c), lambda c: floors.of_us("NOSUCH", c), lambda c: floors.of_market("NQ", c),
    lambda c: floors.of_idx(c, c * 0 + 9e8), lambda c: floors.of_idx(c.iloc[:50], c * 0 + 2e9), lambda c: floors.of_coin("BTC", c * 0 + 5)])
def test_untested_young_or_frozen_prices_are_refused_with_a_reason(got):
    out = got(_closes())
    assert out["rows"] == [] and out["why"]


def test_groups():
    c = _closes()
    assert floors.of_idx(c, c * 0 + 2e9)["tested_on"] == floors.TESTED[floors.IDX]
    assert floors.of_us("GOOG", c)["rows"] and floors.of_us("BRK.B", c)["rows"] and floors.of_coin("PEPE", c)["rows"]
    assert set(floors.TESTED) <= set(floors.table()["floors"])


def test_every_reason_on_the_list_has_words():
    assert {w for r in do_not_hold.listed().values() for w in r["reasons"].split(" + ")} <= set(do_not_hold.WORDS)


def test_do_not_hold_lookup_and_its_end():
    day = date(2026, 12, 25)
    hit = do_not_hold.lookup("NASDAQ:ARAI", day)
    assert hit["as_of"] == "2026-12-21" and hit["fell"] == 79 and hit["middle_pct"] == -43
    assert sum("filings score" in r for r in hit["reasons"]) == 1
    assert do_not_hold.lookup("IDX:ARAI", day) is None and do_not_hold.lookup("NASDAQ:AAPL", day) is None
    assert do_not_hold.lookup("NASDAQ:ARAI", date(2027, 10, 1)) and do_not_hold.lookup("NASDAQ:ARAI", date(2028, 1, 1)) is None
    short = next(t for t, r in do_not_hold.listed().items() if r["reasons"] == "form D")
    assert do_not_hold.lookup(f"US:{short}", date(2027, 6, 1)) is None


def test_green_days_skip_a_day_in_cash_and_wait_for_twenty():
    days = [{"day": str(d.date()), "ret_pct": p} for d, p in zip(pd.bdate_range("2026-11-02", periods=21), [1.0, -0.5, 0.0] * 7, strict=True)]
    got = green_days.view("no-such-account", days)
    assert got["days"] == [7, 14] and got["early"] and got["plan"] is None
    assert got["months"] == [1, 1]  # November only: +7.0% and -3.4%
    assert not green_days.view("crypto-gate-crowd-book", [d | {"ret_pct": 1.0} for d in days])["early"]
    assert green_days.view("x", [])["days"] == [0, 0]


def test_the_planned_shares_belong_to_accounts_that_exist():
    files = [*Path(green_days.__file__).parent.glob("*.py"), api.ROOT / "config" / "paper_books.yaml"]
    known = "\n".join(p.read_text(encoding="utf-8") for p in files)
    assert [rule for rule in green_days.plan() if rule not in known] == []


def test_commodity_list_says_when_it_ends():
    d = json.loads(TestClient(api.app).get("/api/commodity-picks").content)
    assert d["expired"] == (datetime.now(UTC).date().isoformat() > d["until"]) and d["rows"]

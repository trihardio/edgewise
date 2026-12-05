"""The scan popup's Today view (screener/today.py): every finished scan of the day and what it matched."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from edgewise.screener import today

KL = ZoneInfo("Asia/Kuala_Lumpur")


@pytest.fixture
def log(tmp_path, monkeypatch):
    monkeypatch.setattr(today, "DIR", tmp_path)
    monkeypatch.setattr(today, "_tz", lambda: KL)
    return tmp_path


def row(sym, fired=False, grade="C", spec="strategies/a.yaml"):
    return {"symbol": sym, "name": sym, "side": "long", "strategy": "A", "spec": spec, "tf": "1d", "fired": fired,
            "met": 5, "total": 6, "grade": grade, "risk": "medium", "rr": 2.0,
            "plan": {"entry": 10.0, "stop": 9.0, "targets": [12.0], "atr_pct": 3.1}}


def out(rows, venue="binance"):
    return {"market": "crypto", "kind": "swing", "venue": venue, "strategies": [{"name": "A"}], "rows": rows,
            "matches": len(rows), "errors": []}


def at(h, m=0, day=28):
    return datetime(2026, 11, day, h, m, tzinfo=KL).timestamp()


def test_today_keeps_every_match_of_the_day_and_marks_what_is_still_listed(log):
    today.record({"job_id": "a" * 12}, out([row("BTC"), row("ETH")]), at(9))
    today.record({"job_id": "b" * 12}, out([row("BTC", fired=True, grade="B"), row("SOL")]), at(13))
    today.record({"job_id": "c" * 12}, out([row("XRP")], venue="bybit"), at(14))  # another venue: not in this list
    s = today.summary("crypto", "swing", "binance", at(15))
    assert [r["t"] for r in s["runs"]] == [at(9), at(13)]
    by = {r["symbol"]: r for r in s["rows"]}
    assert set(by) == {"BTC", "ETH", "SOL"}
    assert by["BTC"]["times"] == 2 and by["BTC"]["ever_fired"] and by["BTC"]["grade"] == "B" and by["BTC"]["first"] == at(9)
    assert by["ETH"]["listed_now"] is False and by["SOL"]["listed_now"] is True
    assert [r["symbol"] for r in s["rows"]][-1] == "ETH"  # gone from the newest scan: listed after the live ones
    assert "atr_pct" not in by["BTC"]["plan"]  # only what the view needs is kept


def test_today_resets_at_local_midnight_and_keeps_two_days_of_files(log):
    today.record({"job_id": "a" * 12}, out([row("BTC")]), at(23, 50, day=27))
    assert today.summary("crypto", "swing", "binance", at(0, 10))["rows"] == []  # 28 Nov in Kuala Lumpur: empty
    today.record({"job_id": "b" * 12}, out([row("ETH")]), at(0, 20))
    today.record({"job_id": "c" * 12}, out([row("SOL")]), at(0, 30, day=30))
    assert sorted(p.stem for p in log.glob("*.jsonl")) == ["2026-11-30"]  # the 27th and 28th are past two days


def test_yesterday_reads_the_previous_days_file(log):
    today.record({"job_id": "y" * 12}, out([row("DOGE")]), at(22, day=28))
    today.record({"job_id": "t" * 12}, out([row("BTC")]), at(9, day=29))
    now = at(10, day=29)
    assert [r["symbol"] for r in today.summary("crypto", "swing", "binance", now)["rows"]] == ["BTC"]
    y = today.summary("crypto", "swing", "binance", now, days_ago=1)
    assert y["day"] == "2026-11-28" and [r["symbol"] for r in y["rows"]] == ["DOGE"]

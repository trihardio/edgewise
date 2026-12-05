"""Setup Watch (screener/watch.py): when a scan is due, what counts as a new setup, and one tick end to end."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from edgewise.screener import watch

JKT, NY = ZoneInfo("Asia/Jakarta"), ZoneInfo("America/New_York")


def ts(y, mo, d, h, mi, tz):
    return datetime(y, mo, d, h, mi, tzinfo=tz).timestamp()


def test_crypto_due_once_per_closed_bar():
    p = 3600
    bar = 1_800_000_000 - (1_800_000_000 % p)  # a bar boundary
    assert not watch.due("crypto", "intraday", bar - 10, bar + 30, p)        # bar ended 30 s ago: not final yet
    assert watch.due("crypto", "intraday", bar - 10, bar + 61, p)            # 60 s after: due
    assert not watch.due("crypto", "intraday", bar + 61, bar + 600, p)       # already scanned this bar
    assert watch.due("crypto", "intraday", bar + 61, bar + p + 61, p)        # next bar
    assert watch.due("crypto", "swing", None, bar, 86_400)                   # never run: due at once


def test_idx_swing_after_the_close_on_weekdays_only():
    fri_close = ts(2026, 11, 27, 16, 45, JKT)
    assert not watch.due("idx", "swing", ts(2026, 11, 26, 17, 0, JKT), ts(2026, 11, 27, 15, 0, JKT))  # before the close
    assert watch.due("idx", "swing", ts(2026, 11, 26, 17, 0, JKT), fri_close + 60)
    assert not watch.due("idx", "swing", fri_close + 60, fri_close + 3600)                            # once a day
    assert not watch.due("idx", "swing", fri_close + 60, ts(2026, 11, 28, 18, 0, JKT))                # Saturday


def test_stock_intraday_hourly_inside_the_session():
    a = ts(2026, 11, 26, 11, 0, JKT)
    assert watch.due("idx", "intraday", a - 3600, a)
    assert not watch.due("idx", "intraday", a - 600, a)                    # ran 10 minutes ago
    assert not watch.due("idx", "intraday", a - 9000, ts(2026, 11, 26, 19, 0, JKT))  # after the session
    assert watch.due("us", "intraday", None, ts(2026, 11, 26, 3, 0, NY))  # never run: due even when closed


def row(sym, grade="B", fired=True, side="long", spec="strategies/x.yaml"):
    return {"symbol": sym, "spec": spec, "side": side, "fired": fired, "grade": grade, "strategy": "X", "tf": "1d",
            "bar_time": 1, "plan": {"entry": 10, "stop": 9, "targets": [12]}}


def test_filters_and_new_rows():
    s = watch.clean_settings({"min_grade": "B", "fired_only": True, "sides": ["long"], "max_per_scan": 2})
    rows = [row("A"), row("B", grade="C"), row("C", fired=False), row("D", side="short"), row("E"), row("F")]
    assert [r["symbol"] for r in watch.new_rows(rows, set(), s)] == ["A", "E"]          # capped at 2, best first
    assert [r["symbol"] for r in watch.new_rows(rows, {watch.row_key(row("A"))}, s)] == ["E", "F"]
    # setting up -> fired is new; still setting up is not
    prev = {watch.row_key(row("C", fired=False))}
    s2 = watch.clean_settings({"fired_only": False})
    assert watch.row_key(row("C")) not in prev
    assert row("C", fired=False) not in watch.new_rows([row("C", fired=False)], prev, s2)


def test_settings_keep_only_known_values():
    s = watch.clean_settings({"enabled": "yes", "scans": {"idx:swing": False, "evil": True}, "min_grade": "Z",
                              "sides": ["long", "up"], "max_per_scan": 10_000})
    assert s["enabled"] is True and s["scans"]["idx:swing"] is False and "evil" not in s["scans"]
    assert s["min_grade"] == "C" and s["sides"] == ["long"] and s["max_per_scan"] == 30


@pytest.fixture
def tmpwatch(tmp_path, monkeypatch):
    monkeypatch.setattr(watch, "DIR", tmp_path)
    watch.save_settings({"scans": {k: k == "crypto:swing" for k in watch.SCANS}})
    monkeypatch.setattr(watch, "_crypto_period", lambda kind: 86_400)
    return tmp_path


def test_tick_starts_due_scans_then_collects_only_new_rows(tmpwatch):
    jobs = {}

    def start(market, kind, venue):
        jid = f"{len(jobs):012x}"
        jobs[jid] = {"job_id": jid, "status": "running"}
        return jid

    get = jobs.get
    t0 = 1_800_000_000 - (1_800_000_000 % 86_400) + 120
    assert watch.tick(t0, start, get) == [] and len(jobs) == 1           # first tick: starts the one watched scan
    jid = next(iter(jobs))
    assert watch.tick(t0 + 60, start, get) == [] and len(jobs) == 1      # still running: no second start
    jobs[jid] |= {"status": "done", "finished": t0 + 90, "result": {"rows": [row("BTC"), row("ETH", grade="D")]}}
    fresh = watch.tick(t0 + 120, start, get)
    assert [n["symbol"] for n in fresh] == ["BTC"] and fresh[0]["scan"] == "crypto:swing"
    assert [n["symbol"] for n in watch.feed()] == ["BTC"] and not watch.feed()[0]["read"]
    # next day: the same row again is not news, a new one is
    t1 = t0 + 86_400
    watch.tick(t1, start, get)
    jid2 = max(jobs)
    jobs[jid2] |= {"status": "done", "finished": t1 + 30, "result": {"rows": [row("BTC"), row("SOL")]}}
    assert [n["symbol"] for n in watch.tick(t1 + 60, start, get)] == ["SOL"]
    assert watch.mark_read() == 2 and all(n["read"] for n in watch.feed())


def test_watch_routes_change_settings_and_mark_read(tmpwatch):
    from fastapi.testclient import TestClient

    from edgewise.api import app as api
    c = TestClient(api.app)
    r = c.put("/api/watch/settings", json={"min_grade": "B", "scans": {"us:swing": True}})
    assert r.status_code == 200 and r.json()["min_grade"] == "B" and r.json()["scans"]["us:swing"] is True
    assert r.json()["scans"]["crypto:swing"] is True  # untouched keys kept
    assert c.put("/api/watch/settings", json={"min_grade": "Z"}).status_code == 422
    watch._write("feed.json", [{"id": "a", "read": False}, {"id": "b", "read": False}])
    assert c.get("/api/watch").json()["unread"] == 2
    assert c.post("/api/watch/read", json={"ids": ["a"]}).json() == {"marked": 1}
    assert c.get("/api/watch").json()["unread"] == 1
    assert c.delete("/api/watch").status_code == 200 and c.get("/api/watch").json()["items"] == []


def test_one_scan_per_source_and_partial_scans_keep_the_baseline(tmpwatch):
    watch.save_settings({"scans": {k: k in ("crypto:swing", "crypto:intraday", "idx:swing")
                                   for k in watch.SCANS}})
    jobs, started = {}, []

    def start(market, kind, venue):
        jid = f"{len(jobs):012x}"
        jobs[jid] = {"job_id": jid, "status": "running"}
        started.append(f"{market}:{kind}")
        return jid

    t0 = ts(2026, 11, 28, 18, 0, JKT)  # a Saturday: IDX swing is due only because it never ran
    watch.tick(t0, start, jobs.get)
    assert started == ["idx:swing", "crypto:swing"]  # crypto intraday waits: same venue as crypto swing
    st = watch._read("state.json", {})
    cid = st["crypto:swing"]["job_id"]
    jobs[cid] |= {"status": "done", "finished": t0, "result": {"rows": [row("BTC")], "errors": []}}
    watch.tick(t0 + 60, start, jobs.get)
    assert started[-1] == "crypto:intraday"  # the venue is free again
    # crypto swing again, cut short by a 429: BTC unseen this time must not reappear as new next time
    watch._write("state.json", watch._read("state.json", {}) | {"crypto:swing": {
        **watch._read("state.json", {})["crypto:swing"], "job_id": "f" * 12, "collected": None}})
    jobs["f" * 12] = {"job_id": "f" * 12, "status": "done", "finished": t0 + 90,
                      "result": {"rows": [], "errors": ["Binance limited the requests (HTTP 429); the scan is partial"]}}
    watch.tick(t0 + 120, start, jobs.get)
    sw = watch._read("state.json", {})["crypto:swing"]
    assert watch.row_key(row("BTC")) in sw["keys"] and sw["retry_at"] == t0 + 120 + watch.RETRY
    assert "partial" in sw["error"]


def test_old_per_venue_switches_and_baseline_carry_over(tmpwatch):
    s = watch.clean_settings({"scans": {"crypto:swing:binance": False, "crypto:swing:bybit": True,
                                        "crypto:intraday:binance": False, "crypto:intraday:bybit": False}})
    assert s["scans"]["crypto:swing"] is True and s["scans"]["crypto:intraday"] is False
    watch._write("state.json", {"crypto:swing:binance": {"job_id": "a", "collected": "a", "started": 1.0, "keys": ["k"]},
                                "crypto:swing:bybit": {"keys": ["z"]}})
    watch.save_settings({"enabled": False})
    watch.tick(2.0, lambda *a: "b", {}.get)
    st = watch._read("state.json", {})
    assert st["crypto:swing"]["keys"] == ["k"] and not [k for k in st if k.count(":") == 2]


def test_watch_only_rows_never_alert_and_a_kind_with_no_live_strategy_is_not_scanned():
    s = {**watch.DEFAULTS, "min_grade": "D", "fired_only": False}
    r = {"grade": "D", "side": "long", "fired": True}
    assert watch.passes(r, s) and not watch.passes({**r, "watch_only": True}, s)
    assert watch.due("crypto", "intraday", None, 1e9, period=0) is False
    assert watch.due("crypto", "swing", None, 1e9, period=86_400) is True

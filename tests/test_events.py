"""The top bar's "Coming up": FOMC days, filtered feed events, streams and the LIVE window. No network."""

from datetime import UTC, datetime

from edgewise import events

CFG = {
    "window_days": 14, "max_events": 8, "grace_minutes": 5, "impact": "High", "currencies": ["USD"],
    "keywords": ["trump"],
    "streams": [{"url": "https://fed.example/live", "match": ["fomc", "fed chair"]},
                {"url": "https://wh.example/live", "match": ["trump"]}],
    "fomc": {"tz": "America/New_York", "statement": "14:00", "press_conference": "14:30", "decisions": ["2026-12-09"]},
    "manual": [{"title": "Presidential address", "time": "2026-12-02T02:00:00Z", "minutes": 30, "url": "https://wh.example/live"}],
}


def ts(s: str) -> int:
    return int(datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp())


def feed(title, when, currency="USD", impact="High"):
    return {"title": title, "currency": currency, "time": ts(when), "impact": impact}


def test_fomc_day_has_a_decision_and_a_press_conference_in_new_york_time():
    out = events.upcoming([], {**CFG, "manual": []}, now=ts("2026-12-01T00:00:00"))
    assert [e["title"] for e in out] == ["FOMC rate decision", "FOMC press conference"]
    assert out[0]["start"] == ts("2026-12-09T19:00:00")  # 14:00 EST = 19:00 UTC
    assert out[0]["url"] == "https://fed.example/live"


def test_live_only_inside_the_window_and_only_with_a_stream():
    inside = events.upcoming([], {**CFG, "manual": []}, now=ts("2026-12-09T19:10:00"))
    assert inside[0]["title"] == "FOMC rate decision" and inside[0]["live"] is True
    assert inside[1]["live"] is False  # the press conference starts at 19:30
    after = events.upcoming([], {**CFG, "manual": []}, now=ts("2026-12-09T19:31:00"))
    assert [e["title"] for e in after] == ["FOMC press conference"] and after[0]["live"] is True  # 19:30-20:30
    assert events.upcoming([], {**CFG, "manual": []}, now=ts("2026-12-09T21:00:00")) == []


def test_feed_keeps_high_impact_in_chosen_currencies_and_keyword_speeches():
    rows = [feed("Core PCE Price Index m/m", "2026-12-02T13:30:00"),
            feed("CPI y/y", "2026-12-02T00:30:00", currency="AUD"),             # wrong currency
            feed("ISM Services PMI", "2026-12-02T15:00:00", impact="Medium"),   # not high
            feed("President Trump Speaks", "2026-12-03T15:00:00", impact="Low")]  # keyword
    out = events.upcoming(rows, {**CFG, "manual": [], "fomc": {}}, now=ts("2026-12-01T00:00:00"))
    assert [e["title"] for e in out] == ["USD Core PCE Price Index m/m", "USD President Trump Speaks"]
    assert out[1]["url"] == "https://wh.example/live" and out[1]["kind"] == "president"
    assert out[0]["url"] is None  # a data release has no stream, so it is never LIVE


def test_feed_fomc_rows_do_not_repeat_the_fomc_block():
    rows = [feed("FOMC Statement", "2026-12-09T19:00:00"), feed("Federal Funds Rate", "2026-12-09T19:00:00")]
    out = events.upcoming(rows, {**CFG, "manual": []}, now=ts("2026-12-01T00:00:00"))
    assert [e["title"] for e in out] == ["FOMC rate decision", "FOMC press conference"]


def test_manual_event_needs_a_zone_and_is_sorted_with_the_rest():
    bad = {**CFG, "manual": [{"title": "Naive", "time": "2026-12-02T02:00:00"}], "fomc": {}}
    assert events.upcoming([], bad, now=ts("2026-12-01T00:00:00")) == []
    out = events.upcoming([], CFG, now=ts("2026-12-01T00:00:00"))
    assert out[0]["title"] == "Presidential address"


def test_the_real_config_loads_and_has_the_fed_stream():
    cfg = events.load_config()
    assert any("federalreserve.gov" in s["url"] for s in cfg["streams"])
    assert all(isinstance(e["start"], int) for e in events.upcoming([], cfg, now=ts("2026-12-01T00:00:00")))

"""Claude plan usage. The Keychain, the files and the HTTP call are all faked: no live token here."""

import json
import threading
import time
import urllib.error

import pytest
from fastapi.testclient import TestClient

from edgewise.api.app import app
from edgewise.core import usage

_REAL_FETCH = usage._fetch_usage  # the autouse fixture below replaces it for every other test
TOKEN = "sk-ant-oat-SECRET-test-token"
BODY = {"seven_day": {"utilization": 42.5, "resets_at": "2026-11-30T08:00:00+00:00"},
        "five_hour": {"utilization": 130, "resets_at": "2026-11-23T15:00:00Z"}}


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    config, creds = tmp_path / ".claude.json", tmp_path / ".claude" / ".credentials.json"
    creds.parent.mkdir()
    monkeypatch.setattr(usage, "_paths", lambda: (config, creds, False))
    monkeypatch.setattr(usage, "_keychain", lambda: None)
    monkeypatch.setattr(usage, "_fetch_usage", lambda token: pytest.fail("network call not expected"))
    usage._cache.update(at=0.0, value=None)
    usage._last_call.update(at=-usage.FETCH_S, wall=0.0, result=(0, None))
    yield config, creds
    usage._cache.update(at=0.0, value=None)
    usage._last_call.update(at=-usage.FETCH_S, wall=0.0, result=(0, None))


def local_reading(config, age_s, five_hour=55.0):
    config.write_text(json.dumps({"cachedUsageUtilization": {
        "fetchedAtMs": (time.time() - age_s) * 1000,
        "utilization": {"seven_day": {"utilization": 20, "resets_at": "2026-11-30T08:00:00Z"},
                        "five_hour": {"utilization": five_hour, "resets_at": None}}}}))


def test_fresh_local_reading_is_used_without_a_network_call(home):
    local_reading(home[0], age_s=30)
    u = TestClient(app).get("/api/usage").json()["claude"]
    assert set(u) == {"weekly", "five_hour", "checked_at", "stale", "detail"}
    assert u["weekly"] == {"used_percent": 20.0, "resets_at": "2026-11-30T08:00:00Z"}
    assert u["five_hour"] == {"used_percent": 55.0, "resets_at": None}
    assert u["stale"] is False and u["detail"] == "" and u["checked_at"].endswith("Z")


def test_old_reading_asks_anthropic_with_the_file_token(home, monkeypatch):
    local_reading(home[0], age_s=600)
    home[1].write_text(json.dumps({"claudeAiOauth": {"accessToken": TOKEN}}))
    seen = []
    monkeypatch.setattr(usage, "_fetch_usage", lambda token: seen.append(token) or (200, BODY))
    u = usage.read_claude_usage()
    assert seen == [TOKEN]
    assert u["weekly"] == {"used_percent": 42.5, "resets_at": "2026-11-30T08:00:00Z"}
    assert u["five_hour"]["used_percent"] == 100.0  # clamped
    assert u["stale"] is False and u["detail"] == ""


def test_keychain_is_the_fallback_for_the_token(home, monkeypatch):
    monkeypatch.setattr(usage, "_keychain", lambda: {"claudeAiOauth": {"accessToken": TOKEN}})
    seen = []
    monkeypatch.setattr(usage, "_fetch_usage", lambda token: seen.append(token) or (200, BODY))
    assert usage.read_claude_usage()["weekly"]["used_percent"] == 42.5 and seen == [TOKEN]


def test_custom_config_dir_skips_the_keychain(home, monkeypatch):
    monkeypatch.setattr(usage, "_paths", lambda: (home[0], home[1], True))
    monkeypatch.setattr(usage, "_keychain", lambda: pytest.fail("keychain must not be read"))
    assert usage.read_claude_usage()["detail"] == "Sign in to Claude Code to see your plan usage."


@pytest.mark.parametrize("failure, detail", [
    ((401, None), "Open Claude Code and sign in again to read usage."),
    ((500, None), "Claude usage is temporarily unavailable."),
    (ConnectionError(f"boom {TOKEN}"), "Could not refresh Claude usage. Check your connection."),
])
def test_failure_falls_back_to_the_stale_reading_or_says_why(home, monkeypatch, failure, detail):
    home[1].write_text(json.dumps({"claudeAiOauth": {"accessToken": TOKEN}}))

    def fetch(token):
        if isinstance(failure, Exception):
            raise failure
        return failure
    monkeypatch.setattr(usage, "_fetch_usage", fetch)
    none = usage.read_claude_usage()
    assert none == {"weekly": None, "five_hour": None, "checked_at": None, "stale": False, "detail": detail}
    local_reading(home[0], age_s=600)
    stale = usage.read_claude_usage()
    assert stale["stale"] is True and stale["weekly"]["used_percent"] == 20.0
    assert "Last reading from Claude Code" in stale["detail"]


def test_missing_windows_are_null_never_zero(home, monkeypatch):
    home[1].write_text(json.dumps({"claudeAiOauth": {"accessToken": TOKEN}}))
    monkeypatch.setattr(usage, "_fetch_usage", lambda token: (200, {"seven_day": {"utilization": None},
                                                                    "five_hour": {"utilization": 0}}))
    u = usage.read_claude_usage()
    assert u["weekly"] is None and u["five_hour"] == {"used_percent": 0.0, "resets_at": None}
    monkeypatch.setattr(usage, "_fetch_usage", lambda token: (200, {}))
    u = usage.read_claude_usage()
    assert u["weekly"] is None and u["five_hour"] is None
    assert u["detail"] == "Claude did not report these usage windows for this plan."


def test_the_token_never_reaches_the_response(home, monkeypatch):
    home[1].write_text(json.dumps({"claudeAiOauth": {"accessToken": TOKEN, "refreshToken": "rt-SECRET"}}))
    for fetch in (lambda t: (200, BODY), lambda t: (401, None)):
        monkeypatch.setattr(usage, "_fetch_usage", fetch)
        usage._cache.update(at=0.0, value=None)
        text = TestClient(app).get("/api/usage").text
        assert "SECRET" not in text and TOKEN not in text
    def leak(token):
        raise RuntimeError(f"bad token {token}")
    monkeypatch.setattr(usage, "read_claude_usage", lambda: leak(TOKEN))
    usage._cache.update(at=0.0, value=None)
    text = TestClient(app).get("/api/usage").text
    assert "SECRET" not in text and "unavailable" in text


def test_credentials_are_never_written(home, monkeypatch):
    home[1].write_text(json.dumps({"claudeAiOauth": {"accessToken": TOKEN}}))
    before = home[1].stat().st_mtime_ns, home[1].read_text()
    monkeypatch.setattr(usage, "_fetch_usage", lambda token: (401, None))
    usage.read_claude_usage()
    assert (home[1].stat().st_mtime_ns, home[1].read_text()) == before
    assert not home[0].exists()


def test_cached_for_110_seconds_and_concurrent_calls_coalesce(home, monkeypatch):
    calls = []
    gate = threading.Event()

    def slow_read():
        calls.append(1)
        gate.wait(2)
        return {"weekly": None, "five_hour": None, "checked_at": None, "stale": False, "detail": "x"}
    monkeypatch.setattr(usage, "read_claude_usage", slow_read)
    results = []
    threads = [threading.Thread(target=lambda: results.append(usage.get())) for _ in range(5)]
    for t in threads:
        t.start()
    time.sleep(0.1)
    gate.set()
    for t in threads:
        t.join(5)
    assert len(calls) == 1 and len(results) == 5
    usage.get()
    assert len(calls) == 1
    usage._cache["at"] -= usage.CACHE_S + 1
    usage.get()
    assert len(calls) == 2


def test_a_429_is_named_and_the_endpoint_is_called_once_per_ten_minutes(home, monkeypatch):
    home[1].write_text(json.dumps({"claudeAiOauth": {"accessToken": TOKEN}}))
    local_reading(home[0], age_s=600)
    calls = []

    class Opener:  # stands in for urllib's opener: the real _fetch_usage runs, the network does not
        def open(self, req, timeout):
            calls.append(1)
            raise urllib.error.HTTPError(usage.USAGE_URL, 429, "Too Many Requests", {}, None)
    monkeypatch.setattr(usage, "_fetch_usage", _REAL_FETCH)
    monkeypatch.setattr(usage.urllib.request, "build_opener", lambda *handlers: Opener())
    for _ in range(3):
        u = usage.read_claude_usage()
    assert len(calls) == 1
    assert u["stale"] is True and u["weekly"]["used_percent"] == 20.0
    assert u["detail"].startswith("Anthropic is limiting usage reads")
    usage._last_call["at"] -= usage.FETCH_S + 1
    usage.read_claude_usage()
    assert len(calls) == 2


def test_redirects_are_refused():
    assert usage._NoRedirect().redirect_request() is None


def test_reset_times_parse_as_utc():
    assert usage._iso("2026-11-30T08:00:00.123456+07:00") == "2026-11-30T01:00:00Z"
    assert usage._iso(1795430400) == "2026-11-23T10:40:00Z"
    assert usage._iso("garbage") is None and usage._iso(True) is None and usage._iso(None) is None

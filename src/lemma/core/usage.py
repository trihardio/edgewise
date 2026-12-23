"""Claude plan usage: the weekly and five-hour windows of the subscription the bots run on (D-008).

Account limits, not per-answer token counts. Reading them never starts a model turn.
Ported from Lectern's server/llm/usage.js (readClaudeUsage, claudeWindows).

Rules kept from there:
- Claude Code's own recent reading (~/.claude.json) is used when it is under 110 seconds old.
- Otherwise the saved Claude Code sign-in (credentials file, or the macOS Keychain) is used to ask
  Anthropic's usage endpoint. The token is only ever sent to that one host, never refreshed, never
  written, never logged, and never part of a result or an error message.
- A missing window is None, never 0. If the call fails, the older local reading is returned, marked stale.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CACHE_S = 110  # headroom under the UI's two-minute refresh
USAGE_URL = "https://api.anthropic.com/api/oauth/usage"
KEYCHAIN_SERVICE = "Claude Code-credentials"

FETCH_S = 600  # real calls to Anthropic, at most one per 10 minutes (see _fetch_usage)

_lock = threading.Lock()  # one read at a time: concurrent callers wait, then share the cached result
_cache: dict[str, Any] = {"at": 0.0, "value": None}
_last_call: dict[str, Any] = {"at": -FETCH_S, "wall": 0.0, "result": (0, None)}  # at: monotonic, wall: epoch


def _unavailable(detail: str) -> dict[str, Any]:
    return {"weekly": None, "five_hour": None, "checked_at": None, "stale": False, "detail": detail}


def _iso(value: Any) -> str | None:
    """A reset time as UTC ISO. Anthropic sends ISO strings; epoch seconds are accepted too."""
    try:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)) and math.isfinite(value):
            dt = datetime.fromtimestamp(value, UTC)
        elif isinstance(value, str):
            dt = datetime.fromisoformat(value)  # Python 3.11+ reads a trailing Z
            dt = dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)
        else:
            return None
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, OverflowError, OSError):
        return None


def _window(percent: Any, reset: Any) -> dict[str, Any] | None:
    # Missing is NOT zero. Some plans expose only one of the two windows.
    if isinstance(percent, bool) or not isinstance(percent, (int, float)) or not math.isfinite(percent):
        return None
    return {"used_percent": min(100.0, max(0.0, float(percent))), "resets_at": _iso(reset)}


def claude_windows(data: Any) -> dict[str, dict[str, Any] | None]:
    def read(key: str) -> dict[str, Any] | None:
        w = data.get(key) if isinstance(data, dict) else None
        return _window(w.get("utilization"), w.get("resets_at")) if isinstance(w, dict) else None

    return {"weekly": read("seven_day"), "five_hour": read("five_hour")}


# ── the three things that touch the machine or the network (tests replace them) ──
def _paths() -> tuple[Path, Path, bool]:
    """(Claude Code's config json, its credentials json, whether a custom config dir is set)."""
    custom = os.environ.get("CLAUDE_CONFIG_DIR")
    directory = Path(custom) if custom else Path.home() / ".claude"
    config = directory / ".claude.json" if custom else Path.home() / ".claude.json"
    return config, directory / ".credentials.json", bool(custom)


def _keychain() -> Any:
    """Claude Code's sign-in from the macOS Keychain, or None (locked, absent, not a Mac)."""
    if sys.platform != "darwin":
        return None
    try:
        out = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-w"],
                             capture_output=True, text=True, timeout=5, check=False)
        return json.loads(out.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:  # a redirect would carry the token along
        return None


def _fetch_usage(token: str) -> tuple[int, Any]:
    """(HTTP status, parsed body or None). Raises on network failure.

    At most one real call per FETCH_S: the endpoint answered 429 to every caller on 2026-11-24 after being polled about
    once a minute by this app and the VS Code usage bar together. Inside the window the last answer is reused.
    """
    if time.monotonic() - _last_call["at"] < FETCH_S:
        return _last_call["result"]
    req = urllib.request.Request(USAGE_URL, headers={
        "Authorization": f"Bearer {token}", "anthropic-beta": "oauth-2025-04-20", "Accept": "application/json"})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=8) as res:
            result = (res.status, json.loads(res.read().decode("utf-8")))
    except urllib.error.HTTPError as e:
        result = (e.code, None)
    _last_call.update(at=time.monotonic(), wall=time.time(), result=result)
    return result


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _token(credentials: Any) -> str | None:
    oauth = credentials.get("claudeAiOauth") if isinstance(credentials, dict) else None
    token = oauth.get("accessToken") if isinstance(oauth, dict) else None
    return token if isinstance(token, str) and token else None


# ── the reading ──────────────────────────────────────────────
def read_claude_usage() -> dict[str, Any]:
    config_path, credentials_path, custom = _paths()
    config = _read_json(config_path)
    cache = config.get("cachedUsageUtilization") if isinstance(config, dict) else None
    cache = cache if isinstance(cache, dict) else {}
    windows = claude_windows(cache.get("utilization"))
    fetched_ms = cache.get("fetchedAtMs")
    has_cache = (bool(windows["weekly"] or windows["five_hour"]) and not isinstance(fetched_ms, bool)
                 and isinstance(fetched_ms, (int, float)) and math.isfinite(fetched_ms))
    cached = None
    if has_cache:
        cached = {**windows, "checked_at": _iso(fetched_ms / 1000), "stale": True,
                  "detail": "Last reading from Claude Code. Open Claude Code to refresh its sign-in if needed."}
        if time.time() - fetched_ms / 1000 < CACHE_S:
            return {**cached, "stale": False, "detail": ""}

    token = _token(_read_json(credentials_path))
    if token is None and not custom:
        token = _token(_keychain())
    if token is None:
        return cached or _unavailable("Sign in to Claude Code to see your plan usage.")
    try:
        status, body = _fetch_usage(token)
    except Exception:  # noqa: BLE001 — provider errors can carry account details; never forward them
        return cached or _unavailable("Could not refresh Claude usage. Check your connection.")
    if status == 429:  # said so plainly: "open Claude Code" would not help
        limited = "Anthropic is limiting usage reads right now. Trying again in a few minutes."
        return {**cached, "detail": f"{limited} Showing Claude Code's last reading."} if cached else _unavailable(limited)
    if status != 200:
        return cached or _unavailable("Open Claude Code and sign in again to read usage." if status in (401, 403)
                                      else "Claude usage is temporarily unavailable.")
    fresh = claude_windows(body)
    return {**fresh, "checked_at": _iso(_last_call["wall"] or time.time()), "stale": False,
            "detail": "" if fresh["weekly"] or fresh["five_hour"]
            else "Claude did not report these usage windows for this plan."}


def get() -> dict[str, Any]:
    """The reading the route serves: cached for 110 seconds, concurrent calls coalesced."""
    with _lock:
        if _cache["value"] is not None and time.monotonic() - _cache["at"] < CACHE_S:
            return _cache["value"]
        try:
            value = read_claude_usage()
        except Exception:  # noqa: BLE001 — same rule: nothing from a failure reaches the caller
            value = _unavailable("Claude usage is unavailable. Check your sign-in and connection.")
        _cache.update(at=time.monotonic(), value=value)
        return value

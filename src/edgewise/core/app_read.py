"""Read any screen's data from the running Lemma API, for the bots (tool `app.read`, CLI `python -m edgewise app PATH`).

GET only, and only paths under /api/ on this machine's API, so a bot can read what Rassam sees in the app
(Quant, Brief, World week, Screener …) but never change anything. Long answers are cut so one read cannot fill
the bot's context; the cut is marked."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BASE = os.environ.get("EDGEWISE_API", "http://127.0.0.1:8000")
LIMIT = 40_000  # characters of JSON a bot gets from one read (the World week report is about 30k)
# POST-only actions and bot runs a read must never reach, even by GET (a bot starting a bot is a credit drain).
BLOCKED = ("/api/bots", "/api/agents", "/api/workflows/run")


def check_path(path: str) -> str:
    """The path, normalised, or ValueError when a bot may not read it."""
    p = path.strip()
    if p.startswith(("http://", "https://")):
        raise ValueError("Give a path such as /api/quant/meta, not a full URL.")
    if not p.startswith("/"):
        p = "/" + p
    if not p.startswith("/api/"):
        p = "/api" + p
    if ".." in urllib.parse.urlsplit(p).path or p.startswith(BLOCKED):
        raise ValueError(f"{p[:80]} is not readable from here.")
    return p


def read(path: str, limit: int = LIMIT, timeout: float = 120.0) -> str:
    """Compact JSON of GET `path`, cut to `limit` characters with a note saying so."""
    p = check_path(path)
    try:
        with urllib.request.urlopen(BASE + p, timeout=timeout) as r:  # BASE is this machine's API
            body: Any = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return json.dumps({"error": e.code, "detail": e.read().decode("utf-8", "replace")[:500], "path": p})
    except (urllib.error.URLError, TimeoutError) as e:
        return json.dumps({"error": "unreachable", "detail": f"The Lemma API did not answer ({e}). Is `make api` running?"})
    return cut(json.dumps(shrink(body), ensure_ascii=False, separators=(",", ":")), limit)


KEEP = 60  # items of a long list a bot gets: years of chart history would hide today's value past the cut
_TIME_KEYS = {"t", "time", "date", "ts", "day", "week"}


def _is_series(xs: list[Any]) -> bool:
    x = xs[-1]
    return isinstance(x, (int, float, list)) or (isinstance(x, dict) and bool(_TIME_KEYS & x.keys()))


def shrink(o: Any) -> Any:
    """Lists longer than KEEP shrink to KEEP items: a time series keeps its newest, a ranked list its first. A note
    string in the list says how many were left out."""
    if isinstance(o, dict):
        return {k: shrink(v) for k, v in o.items()}
    if isinstance(o, list):
        if len(o) <= KEEP:
            return [shrink(v) for v in o]
        n = len(o) - KEEP
        if _is_series(o):
            return [f"[{n} older items left out]", *(shrink(v) for v in o[-KEEP:])]
        return [*(shrink(v) for v in o[:KEEP]), f"[{n} more items left out]"]
    return o


def cut(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n[cut: {len(text) - limit:,} more characters. Ask a narrower path or add query parameters.]"

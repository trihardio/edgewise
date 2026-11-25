"""The top bar's "Coming up": the next market-moving events with their start time and, where one exists, an official stream.

Three sources, all free and none of them AI: the FOMC decision days in config/events.yaml, this week's Forex Factory
export (the Quant release calendar) and `manual:` entries from the same file. `live` is the clock saying the event's window
is open, not a check of the stream itself: the link goes to the official page, which shows whether it is broadcasting.
"""

from __future__ import annotations

import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "events.yaml"
FOMC_TITLES = ("fomc statement", "federal funds rate", "fomc press conference")  # the FOMC block already covers these
SPEECH_WORDS = ("speaks", "press conference", "testifies", "address")


def load_config(path: Path = CONFIG) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _stream(title: str, cfg: dict[str, Any]) -> str | None:
    low = title.lower()
    for s in cfg.get("streams") or []:
        if any(str(k).lower() in low for k in s.get("match") or []):
            return s["url"]
    return None


def _kind(title: str) -> str:
    low = title.lower()
    if any(k in low for k in ("fomc", "fed chair", "powell", "warsh", "federal funds")):
        return "fed"
    if any(k in low for k in ("trump", "white house", "presidential")):
        return "president"
    return "data"


def _event(title: str, start: int, minutes: int, impact: str, source: str, url: str | None, kind: str | None = None) -> dict[str, Any]:
    return {"title": title, "start": start, "end": start + minutes * 60, "impact": impact, "kind": kind or _kind(title),
            "url": url, "source": source}


def _fomc(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    f = cfg.get("fomc") or {}
    if not f.get("decisions"):
        return []
    tz = ZoneInfo(f.get("tz", "America/New_York"))
    url = _stream("fomc", cfg)
    out = []
    for d in f["decisions"]:
        day = d if isinstance(d, date) else date.fromisoformat(str(d))
        for label, key, minutes in (("FOMC rate decision", "statement", 30), ("FOMC press conference", "press_conference", 60)):
            hh, mm = str(f.get(key, "14:00")).split(":")
            start = datetime(day.year, day.month, day.day, int(hh), int(mm), tzinfo=tz)
            out.append(_event(label, int(start.timestamp()), minutes, "High", "FOMC calendar", url, "fed"))
    return out


def _manual(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for m in cfg.get("manual") or []:
        try:
            t = m["time"] if isinstance(m["time"], datetime) else datetime.fromisoformat(str(m["time"]))
            if t.tzinfo is None:
                continue  # a time without a zone would be a guess
            out.append(_event(str(m["title"]), int(t.timestamp()), int(m.get("minutes", 60)), "High", "config/events.yaml",
                              m.get("url") or _stream(str(m["title"]), cfg)))
        except (KeyError, TypeError, ValueError):
            continue
    return out


def _from_feed(rows: list[dict[str, Any]], cfg: dict[str, Any], fomc_days: set[date]) -> list[dict[str, Any]]:
    words = [str(k).lower() for k in cfg.get("keywords") or []]
    currencies = set(cfg.get("currencies") or [])
    out = []
    for r in rows:
        title = f"{r.get('currency', '')} {r.get('title', '')}".strip()
        low = r.get("title", "").lower()
        wanted = (r.get("impact") == cfg.get("impact", "High") and r.get("currency") in currencies) or any(k in low for k in words)
        if not wanted:
            continue
        day = datetime.fromtimestamp(r["time"], UTC).date()
        if low in FOMC_TITLES and (day in fomc_days or day - timedelta(days=1) in fomc_days):
            continue
        url = _stream(low, cfg)
        minutes = 60 if url and any(w in low for w in SPEECH_WORDS) else 0
        out.append(_event(title, r["time"], minutes, r.get("impact", "Low"), "Forex Factory", url))
    return out


def upcoming(feed: list[dict[str, Any]], cfg: dict[str, Any], now: float | None = None) -> list[dict[str, Any]]:
    """Events still ahead or in progress, soonest first. `live`: has a stream and the window is open now."""
    t = int(now if now is not None else time.time())
    grace = int(cfg.get("grace_minutes", 5)) * 60
    horizon = t + int(cfg.get("window_days", 14)) * 86400
    fomc = _fomc(cfg)
    days = {datetime.fromtimestamp(e["start"], ZoneInfo("America/New_York")).date() for e in fomc}
    events = [*fomc, *_manual(cfg), *_from_feed(feed, cfg, days)]
    out = []
    for e in events:
        shown_until = e["end"] if e["url"] else e["start"] + grace
        if shown_until <= t or e["start"] > horizon:
            continue
        out.append({**e, "live": bool(e["url"]) and e["start"] <= t < e["end"]})
    out.sort(key=lambda e: (not e["live"], e["start"]))
    return out[: int(cfg.get("max_events", 8))]

"""Keeps the IDX brief current without anyone asking: fetch the day's data after the close, write the brief.

refresh()   update the cached bars and write the brief for the newest finished session (no-op when it is on disk).
start()     a background thread in the API process: on weekdays from 16:35 Jakarta it tries refresh() every 20
            minutes until that day's brief exists (the exchange's summary appears some time after the close; when it
            is not out yet the next try picks it up). Set LEMMA_NO_SCHEDULER=1 to turn it off.
morning()   what the US session did after the brief was written, for the brief's morning table.

No AI and no orders: this only reads public data and writes data/briefs/<date>.json.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd

from lemma.brief import build, data

JKT = ZoneInfo("Asia/Jakarta")
log = logging.getLogger("lemma.brief")
_lock = threading.Lock()
_started = False
_night: dict[str, Any] = {"at": 0.0, "value": None}


def _recent_weekdays(now: datetime, n: int = 7) -> list[pd.Timestamp]:
    """The last `n` calendar days up to today that are weekdays; today only once the session is over (16:15)."""
    out = []
    for k in range(n, -1, -1):
        day = (now - timedelta(days=k)).date()
        if day.weekday() >= 5:
            continue
        if k == 0 and (now.hour, now.minute) < (16, 15):
            continue
        out.append(pd.Timestamp(day))
    return out


def refresh(force: bool = False, live: bool = True) -> dict[str, Any]:
    """Fetch what is missing and write the newest brief. Returns {date, path, wrote, official, yahoo}."""
    with _lock:
        now = datetime.now(JKT)
        off = data.update_official(_recent_weekdays(now))  # holidays come back empty and are simply skipped
        data.update_brokers(_recent_weekdays(now))  # market-wide broker totals for the foreign-flow section
        yh = data.update(full=False, stocks=True)  # Yahoo's stock bars supply the opens the exchange leaves at 0
        ctx = build.Context.load()
        date = ctx.last_date().date().isoformat()
        if not force and build.path_for(date).exists():
            return {"date": date, "path": str(build.path_for(date)), "wrote": False, "official": off, "yahoo": yh}
        path = build.write(date, ctx, live=live)
        return {"date": date, "path": str(path), "wrote": True, "official": off, "yahoo": yh}


def _owed(now: datetime) -> str | None:
    """The newest finished session when its brief is not on disk: the Mac slept through that evening's window."""
    days = _recent_weekdays(now)
    last = days[-1].date().isoformat() if days else None
    return last if last and not build.path_for(last).exists() else None


def _loop() -> None:
    tried = None  # outside the evening window a missing session is asked for once, so a holiday is not fetched all day
    while True:
        now = datetime.now(JKT)
        due = now.weekday() < 5 and (16, 35) <= (now.hour, now.minute) <= (21, 0)
        owed = _owed(now)
        catch_up = not due and owed is not None and owed != tried
        if catch_up:
            tried = owed
        if (due and not build.path_for(now.date().isoformat()).exists()) or catch_up:
            try:
                out = refresh()
                log.info("brief refresh: %s wrote=%s", out["date"], out["wrote"])
            except Exception:
                log.exception("brief refresh failed")
        try:  # round 12: the IHSG call's champion and challengers, logged before the next open (brief/challengers.py)
            from lemma.brief import challengers

            got = challengers.log_ihsg()
            if got:
                log.info("IHSG shadow calls logged: %s", ", ".join(got))
        except Exception:
            log.exception("IHSG shadow log failed")
        try:  # round 23: the warning beside Jakarta stocks with a weak quarter, once a day
            from lemma.data import weak_quarter

            if got := weak_quarter.daily():
                log.info("weak quarters: %d stocks flagged at the close of %s", len(got["flagged"]), got["as_of"])
        except Exception:
            log.exception("weak quarter refresh failed")
        time.sleep(20 * 60)


def start() -> None:
    global _started
    if _started or os.environ.get("LEMMA_NO_SCHEDULER"):
        return
    _started = True
    threading.Thread(target=_loop, name="brief-daily", daemon=True).start()


def morning(brief_date: str) -> dict[str, Any] | None:
    """The S&P 500's move in the US session that ended after `brief_date`'s 16:30 Jakarta, once it is final."""
    if time.monotonic() - _night["at"] < 600 and _night["value"] and _night["value"].get("for") == brief_date:
        return _night["value"]
    import yfinance as yf

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    try:
        h = yf.Ticker("^GSPC").history(period="10d", interval="1d", auto_adjust=False)
    except Exception:  # noqa: BLE001 - the brief still shows without the morning line
        return None
    h = h.dropna(subset=["Close"])
    if len(h) < 2:
        return None
    cut = data.decision_time(pd.DatetimeIndex([pd.Timestamp(brief_date)]))[0]
    closes = (pd.DatetimeIndex(h.index.date) + pd.Timedelta("16:00:00")).tz_localize("America/New_York").tz_convert("UTC")
    after = [k for k, t in enumerate(closes) if t > cut and t <= pd.Timestamp.now(tz="UTC")]
    if not after or after[0] == 0:
        return None
    k = after[0]
    out = {"for": brief_date, "bar_date": str(h.index[k].date()),
           "spx_pct": float(100 * (h["Close"].iloc[k] / h["Close"].iloc[k - 1] - 1))}
    _night.update(at=time.monotonic(), value=out)
    return out

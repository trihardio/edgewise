"""ALFRED vintages (free, no key): a series as it stood on one date, and the date a month's CPI was first published.

alfredgraph.csv?id=X&vintage_date=D returns every observation the St. Louis Fed held on D, with the values of that
day. Past vintages never change, so each answer is cached forever under data/cache/quant/alfred/.
The release date of a reference month = the first vintage that contains it, found by bisection on the calendar.
"""

from __future__ import annotations

import io
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

URL = "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={d}&cosd={start}"
CACHE = Path(__file__).resolve().parents[4] / "data" / "cache" / "quant" / "alfred"
START = "2005-01-01"  # 12-month changes from 2006 need the year before


_gate, _last = threading.Lock(), [0.0]
MIN_GAP = 0.5  # seconds between requests over all threads: the St. Louis Fed answers 403 to a burst


def _http(url: str) -> str:
    err: Exception | None = None
    for attempt in range(8):
        with _gate:
            time.sleep(max(0.0, _last[0] + MIN_GAP - time.monotonic()))
            _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Edgewise"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 404:  # the series did not exist on that date
                return "observation_date,none\n"
            err = e
            time.sleep(45 * (attempt + 1) if e.code in (403, 429) else 2 * (attempt + 1))
        except Exception as e:  # noqa: BLE001 - retry any network failure
            err = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"ALFRED request failed: {err}")


def vintage(sid: str, day: pd.Timestamp) -> pd.Series:
    """The series as known on `day` (monthly, indexed by reference month)."""
    f = CACHE / f"{sid}-{day.date()}.csv"
    if f.exists():
        text = f.read_text()
    else:
        text = _http(URL.format(sid=sid, d=day.date(), start=START))
        if not text.startswith("observation_date"):
            raise RuntimeError(f"ALFRED {sid} {day.date()}: {text[:80]!r}")
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    df = pd.read_csv(io.StringIO(text))
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(df.iloc[:, 0])
    return s.dropna().astype(float).rename(sid)


def vintages(sid: str, days: list[pd.Timestamp], workers: int = 3) -> dict[pd.Timestamp, pd.Series]:
    with ThreadPoolExecutor(workers) as ex:
        return dict(zip(days, ex.map(lambda d: vintage(sid, d), days), strict=True))


def release_date(sid: str, month: pd.Timestamp) -> pd.Timestamp:
    """First calendar day on which `month` (a first-of-month date) is in the vintage. Window: day 1 to day 40 after."""
    lo = month + pd.Timedelta(days=1)
    hi = min(month + pd.DateOffset(months=1) + pd.Timedelta(days=40), pd.Timestamp.today().normalize())
    if month not in vintage(sid, hi).index:
        raise RuntimeError(f"{sid} {month.date()} not published by {hi.date()}")
    while lo < hi:  # invariant: not in vintage(lo - 1), in vintage(hi)
        mid = lo + (hi - lo) // 2
        if month in vintage(sid, mid).index:
            hi = mid
        else:
            lo = mid + pd.Timedelta(days=1)
    return hi.normalize()


def release_dates(sid: str, months: list[pd.Timestamp], workers: int = 3) -> pd.Series:
    with ThreadPoolExecutor(workers) as ex:
        return pd.Series(list(ex.map(lambda m: release_date(sid, m), months)), index=months, name=sid)

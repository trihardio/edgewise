"""Round 13 W4 data D3: US macro release times (CPI, NFP) and FOMC statement times, 2020-01..2026-12-10.

CPI (CPIAUCSL) and NFP (PAYEMS) release DATES: ALFRED vintages (St. Louis Fed, free, no key). The release date of a
reference month = the first vintage date that holds it, found by bisection (same method as round 9's alfred.py, own
cache here). BLS itself answers scripts with HTTP 403 (checked 2026-12-11), so it is not used. Release minute:
08:30 America/New_York. FOMC: scheduled meetings from the federalreserve.gov calendar pages saved in
data/cache/round13_crypto/fed/ (statement link date = decision day; notation votes, unscheduled and cancelled
meetings dropped), statement minute 14:00 America/New_York.

  .venv/bin/python -I scripts/research/crypto_round13/fetch_events.py
Writes data/results/research/crypto_round13/events.csv (kind, date, t_utc).
"""

from __future__ import annotations

import io
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache" / "round13_crypto"
OUT = ROOT / "data" / "results" / "research" / "crypto_round13"
URL = "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={d}&cosd=2019-06-01"
TODAY = pd.Timestamp("2026-12-11")
NY = "America/New_York"


def _http(url: str) -> str:
    for attempt in range(8):
        time.sleep(0.6)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "observation_date,none\n"
            time.sleep(30 * (attempt + 1) if e.code in (403, 429) else 2 * (attempt + 1))
        except Exception:  # noqa: BLE001 - retry any network failure
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"ALFRED failed {url}")


def vintage(sid: str, day: pd.Timestamp) -> pd.Series:
    f = CACHE / "alfred" / f"{sid}-{day.date()}.csv"
    if f.exists():
        text = f.read_text()
    else:
        text = _http(URL.format(sid=sid, d=day.date()))
        if not text.startswith("observation_date"):   # payload check: never cache an error page
            raise RuntimeError(f"ALFRED {sid} {day.date()}: {text[:80]!r}")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    df = pd.read_csv(io.StringIO(text))
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(df.iloc[:, 0])
    return s.dropna()


def release_date(sid: str, month: pd.Timestamp) -> pd.Timestamp | None:
    lo = month + pd.Timedelta(days=1)
    hi = min(month + pd.DateOffset(months=1) + pd.Timedelta(days=75), TODAY - pd.Timedelta(days=1))
    if month not in vintage(sid, hi).index:
        return None    # not published (yet, or ever: October 2025 CPI)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if month in vintage(sid, mid).index:
            hi = mid
        else:
            lo = mid + pd.Timedelta(days=1)
    return hi.normalize()


def fomc() -> list[pd.Timestamp]:
    days = []
    for f in sorted((CACHE / "fed").glob("*.htm")):
        t = f.read_text(errors="ignore")
        if "fomchistorical" in f.name:
            # historical page: <h5>Month D-D Meeting - YYYY</h5> blocks; keep two-day or one-day scheduled meetings
            for h in re.findall(r"<h5[^>]*>([^<]*)</h5>", t):
                if "Meeting" not in h or re.search(r"unscheduled|cancelled|notation", h):
                    continue
                m = re.match(r"(\w+)(?:/(\w+))? (\d+)(?:-(\d+))? Meeting - (\d{4})", h.strip())
                if not m:
                    raise RuntimeError(f"unparsed {h!r}")
                mon = m.group(2) or m.group(1)
                day = m.group(4) or m.group(3)
                days.append(pd.Timestamp(f"{day} {mon} {m.group(5)}"))
            continue
        secs = sorted((int(m.group(1)), m.start()) for m in re.finditer(r"(\d{4}) FOMC Meetings", t))
        secs = sorted(secs, key=lambda x: x[1])
        for k, (_yr, pos) in enumerate(secs):
            s = t[pos: secs[k + 1][1] if k + 1 < len(secs) else len(t)]
            for r in re.split(r"fomc-meeting__month", s)[1:]:
                dt = re.search(r"fomc-meeting__date[^>]*>([^<]*)<", r)
                st = re.search(r"monetary(\d{8})a\.htm", r)
                if not dt or not st or "-" not in dt.group(1) or re.search(r"notation|unscheduled|cancel", dt.group(1)):
                    continue
                days.append(pd.Timestamp(st.group(1)))
    return sorted(set(d for d in days if pd.Timestamp("2020-01-01") <= d <= TODAY))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    months = pd.date_range("2019-12-01", "2026-11-01", freq="MS")
    for sid, kind in (("CPIAUCSL", "CPI"), ("PAYEMS", "NFP")):
        for m in months:
            d = release_date(sid, m)
            if d is not None:
                rows.append({"kind": kind, "ref_month": m.date(), "date": d.date(), "local": "08:30"})
        print(kind, "done", flush=True)
    for d in fomc():
        rows.append({"kind": "FOMC", "ref_month": None, "date": d.date(), "local": "14:00"})
    ev = pd.DataFrame(rows)
    ev = ev.drop_duplicates(["kind", "date"])
    ev["t_utc"] = [pd.Timestamp(f"{d} {h}").tz_localize(NY).tz_convert("UTC") for d, h in zip(ev["date"], ev["local"])]
    ev = ev[(ev["t_utc"] >= pd.Timestamp("2020-01-01", tz="UTC"))].sort_values("t_utc")
    ev.to_csv(OUT / "events.csv", index=False)
    print(ev.groupby([ev["kind"], pd.to_datetime(ev["date"]).dt.year]).size().unstack(0).to_string(), flush=True)


if __name__ == "__main__":
    main()

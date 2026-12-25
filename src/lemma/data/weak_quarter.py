"""Jakarta stocks whose latest quarter shows a loss, or a small profit for their price: a warning, never a filter (round 23, lab idx_weak).

The rule is the reviewer's (scripts/research/round23/review_idx_weak/report.md, flag.py):
- quarter net profit x 4 / market value on the evening of the upload. Shares are the LISTED shares of the exchange's daily summary; profit
  divided by earnings per share gave wrong share counts;
- ranked among the reports of the last 243 sessions whose stock traded Rp 1.5bn a day or more (20-day mean), at least 60 of them;
- 15 versions: the lowest 10, 20 or 30%, each for 20, 40, 60, 90 or 140 sessions. Flagged while 8 or more agree, which comes to the lowest
  tenth for 60 sessions or the lowest fifth for 40. A newer report, or the same one uploaded again, starts over.

Review: flagged liquid stocks trailed the other liquid stocks in seven of eight calendar years (t -2.8). Selling them helped three paper
books by about 2 points a year (18.9 to 21.0%, t 1.4), most of it in 2022. A small help.

`daily()` runs in the brief's loop (brief/daily.py): it reads idx.id's report list once a day, downloads the new reports of liquid stocks one
at a time, and writes data/cache/weak_quarter.csv (one row a report) and weak_quarter.json (what is flagged now). The table starts from
config/round23/weak_quarter_seed.csv, made by scripts/research/round23/wire_weak_quarter.py.
"""

from __future__ import annotations

import http.client
import io
import json
import logging
import re
import time
import urllib.error
import urllib.parse
import zipfile
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

log = logging.getLogger("lemma.brief")
ROOT = Path(__file__).resolve().parents[3]
SEED = ROOT / "config" / "round23" / "weak_quarter_seed.csv"
TABLE = ROOT / "data" / "cache" / "weak_quarter.csv"
NOW = ROOT / "data" / "cache" / "weak_quarter.json"
JKT = ZoneInfo("Asia/Jakarta")
LIQUID, WINDOW, ENOUGH = 1.5e9, 243, 60  # rupiah a day, sessions, reports
CUTS, HOLDS, VOTES = (0.1, 0.2, 0.3), (20, 40, 60, 90, 140), 8
PERIODS = ("tw1", "tw2", "tw3", "audit")
QUARTER = ("first", "second", "third", "fourth")
KEY = ["code", "year", "per"]
FACT = re.compile(r'contextRef="(?:CurrentYearDuration|CurrentYearInstant)"[^>]*>([^<]{1,120})</[\w-]+:(ProfitLossAttributableToParentEntity|ProfitLoss|'
                  r"DescriptionOfPresentationCurrency|ConversionRateAtReportingDateIfPresentationCurrencyIsOtherThanRupiah)>")
RETRY = 3 * 3600  # seconds until a read that failed is tried again


def _site(path: str, **params: Any) -> bytes:
    from lemma.forwardtest import idx_events

    return idx_events._get(path, **params)


# ── the rule ──
def votes(rank: float, age: int) -> int:
    return sum(rank <= c and age < h for c in CUTS for h in HOLDS)


def flagged(t: pd.DataFrame, days: pd.DatetimeIndex) -> dict[str, dict[str, Any]]:
    """{code: {known, report, yield_pct, left}} at the close of days[-1]. `left`: sessions the flag still lasts, this one included."""
    t = t.assign(n=days.searchsorted(t["day"], side="right") - 1).sort_values(["day", "time"], kind="stable")
    pool = t[(t["v20"] >= LIQUID) & t["ey"].notna()]
    out = {}
    for r in pool[pool.index.isin(t.drop_duplicates("code", keep="last").index)].itertuples():
        ey = pool["ey"][(pool["n"] <= r.n) & (pool["n"] > r.n - WINDOW)]
        if len(ey) < ENOUGH:
            continue
        rank, age = ((ey < r.ey).sum() + (ey == r.ey).sum() / 2) / len(ey), len(days) - 1 - r.n
        left = sum(votes(rank, a) >= VOTES for a in range(age, max(HOLDS)))
        if left:
            out[r.code] = {"known": f"{r.time:%Y-%m-%d}", "report": f"{QUARTER[PERIODS.index(r.per)]} quarter of {r.year}",
                           "yield_pct": round(100 * r.ey, 1), "left": int(left)}
    return out


# ── new reports ──
def table() -> pd.DataFrame:
    return pd.read_csv(TABLE if TABLE.exists() else SEED, parse_dates=["time", "day"], encoding="utf-8")


def ended(today: date) -> list[tuple[int, str]]:
    """The four newest periods that are over, the newest first."""
    q = today.year * 4 + (today.month - 1) // 3
    return [((q - k) // 4, PERIODS[(q - k) % 4]) for k in range(1, 5)]


def uploads(periods: list[tuple[int, str]], get: Callable[..., bytes], pause: float) -> pd.DataFrame:
    """code, year, per, time (the last upload of its instance.zip), path. Raises when a list is cut short."""
    rows = []
    for year, per in periods:
        got = json.loads(get("/primary/ListedCompany/GetFinancialReport", indexFrom=1, pageSize=2000, year=year, reportType="rdf",
                             EmitenType="s", periode=per, kodeEmiten="", SortColumn="KodeEmiten", SortOrder="asc"))
        if len(got["Results"]) < int(got["ResultCount"]):
            raise RuntimeError(f"idx.id gave {len(got['Results'])} of {got['ResultCount']} reports for {per} {year}")
        rows += [(e["KodeEmiten"].strip(), year, per, a["File_Modified"], a["File_Path"]) for e in got["Results"] for a in e["Attachments"]
                 if a["File_Name"].lower() == "instance.zip"]
        time.sleep(pause)
    d = pd.DataFrame(rows, columns=[*KEY, "time", "path"])
    d["time"] = pd.to_datetime(d["time"], format="ISO8601").dt.floor("s")
    return d.sort_values("time", kind="stable").drop_duplicates(KEY, keep="last")


def profit(blob: bytes) -> tuple[float, float]:
    """(net profit of the owners since 1 January in the report's own money, rupiah for one unit of it)."""
    z = zipfile.ZipFile(io.BytesIO(blob))
    name = next(n for n in z.namelist() if n.lower().endswith((".xbrl", ".xml")))
    if z.getinfo(name).file_size > 100_000_000:
        raise ValueError("the report unpacks to over 100 MB")
    f = {tag: value.strip() for value, tag in FACT.findall(z.read(name).decode("utf-8", "replace")) if value.strip()}
    ni = float(f.get("ProfitLossAttributableToParentEntity") or f["ProfitLoss"])
    if not re.search("USD|Dollar", f.get("DescriptionOfPresentationCurrency", ""), re.IGNORECASE):
        return ni, 1.0
    fx = float(f.get("ConversionRateAtReportingDateIfPresentationCurrencyIsOtherThanRupiah") or 0)
    return ni, fx if 5_000 <= fx <= 30_000 else 15_500.0  # the reviewer's rate for a report that gives none


def market(day: pd.Timestamp, off: pd.DataFrame) -> pd.DataFrame:
    """v20 (mean rupiah traded in 20 sessions) and mv (close x listed shares) of every stock at the close of `day`."""
    # shortcut: a new install has fewer than 20 summaries at first and averages those; fetch older ones if its flags look odd
    last = off[off["date"].isin(np.sort(off.loc[off["date"] <= day, "date"].unique())[-20:])].sort_values("date", kind="stable")
    held = last[["close", "listed"]].where(last[["close", "listed"]] > 0).groupby(last["code"]).last()
    return pd.DataFrame({"v20": last.groupby("code")["value"].sum() / last["date"].nunique(), "mv": held["close"] * held["listed"]})


def add(t: pd.DataFrame, seen: pd.DataFrame, off: pd.DataFrame, get: Callable[..., bytes], pause: float) -> tuple[pd.DataFrame, str | None]:
    """The table with the reports of `seen` it lacks, or holds from an earlier upload, and why it stopped early if it did. A report waits until the exchange's summary of its
    evening is on disk (`off`). A stock too small to be ranked gets a row without figures and no download."""
    rows = {(r["code"], r["year"], r["per"]): r for r in t.to_dict("records")}
    path = {(r.code, r.year, r.per): r.path for r in seen.itertuples()}
    sessions, last = pd.DatetimeIndex(np.sort(off["date"].unique())), off["date"].max()
    figures: dict[pd.Timestamp, pd.DataFrame] = {}
    error = None

    def read(key: tuple[str, int, str]) -> tuple[float, float]:
        time.sleep(pause)
        try:
            return profit(get(urllib.parse.quote(path[key])))
        except urllib.error.HTTPError as e:
            if e.code not in (404, 410):
                raise
            log.warning("weak quarter: the file of %s %s %s is gone", *key)  # one lost file must not hold up every later report
            return np.nan, np.nan
        except (zipfile.BadZipFile, StopIteration, KeyError, ValueError) as e:
            log.warning("weak quarter: %s %s %s cannot be read: %s", *key, e)
            return np.nan, np.nan

    try:
        for r in seen.itertuples():
            key, up = (r.code, r.year, r.per), r.time.normalize()
            if key in rows and rows[key]["time"] >= r.time:
                continue
            if pd.offsets.BDay().rollback(up) > last or up < sessions[0]:
                continue
            day = sessions[sessions.searchsorted(up, side="right") - 1]
            if day not in figures:
                figures[day] = market(day, off)
            v20, mv = figures[day].loc[r.code] if r.code in figures[day].index else (0.0, np.nan)
            row = {"code": r.code, "year": r.year, "per": r.per, "time": r.time, "day": day, "ni": np.nan, "fx": np.nan, "v20": v20, "ey": np.nan}
            if v20 >= LIQUID:
                row["ni"], row["fx"] = read(key)
                quarter = row["ni"]
                if r.per != "tw1":  # profit runs from 1 January: take off what the report before it had
                    before = (r.code, r.year, PERIODS[PERIODS.index(r.per) - 1])
                    old = rows.get(before)
                    if old and np.isnan(old["ni"]) and before in path:
                        old["ni"], old["fx"] = read(before)
                    same = old and old["time"] <= r.time and (old["fx"] == 1) == (row["fx"] == 1)
                    quarter = row["ni"] - old["ni"] if same else np.nan
                row["ey"] = 4 * quarter * row["fx"] / mv
            rows[key] = row
    except (OSError, http.client.HTTPException) as e:  # refused or cut off: keep what is read, the rest waits for the next try
        error = f"{type(e).__name__}: {e}"[:200]
    return pd.DataFrame(list(rows.values()))[t.columns], error


# ── once a day ──
def _sessions(official: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Every session since 2021: the Yahoo panel's dates, and the exchange's own."""
    from lemma.brief import data

    panel = pd.read_parquet(data.CACHE / "idx_daily.parquet", columns=[]).index.get_level_values("date").unique()
    return pd.DatetimeIndex(panel).union(official).sort_values()


def refresh(get: Callable[..., bytes] = _site, pause: float = 1.0) -> dict[str, Any]:
    """Read what is new and write both files. A list that cannot be read leaves the table as it was; the flags still age."""
    from lemma.brief import data

    now, t, error = datetime.now(JKT), table(), None
    off = pd.read_parquet(data.CACHE / "idx_official.parquet", columns=["date", "code", "close", "value", "listed"],
                          filters=[("date", ">=", pd.Timestamp(now.date()) - pd.Timedelta(days=150))]).drop_duplicates(["date", "code"], keep="last")
    days = _sessions(pd.DatetimeIndex(off["date"].unique()))
    try:
        t, error = add(t, uploads(ended(now.date()), get, pause), off, get, pause)
        TABLE.parent.mkdir(parents=True, exist_ok=True)
        t.to_csv(TABLE.with_suffix(".tmp"), index=False, encoding="utf-8", lineterminator="\n", float_format="%.9g")
        TABLE.with_suffix(".tmp").replace(TABLE)
    except Exception as e:  # noqa: BLE001 - no network is a normal evening
        error = f"{type(e).__name__}: {e}"[:200]
    if error:
        log.warning("weak quarter: %s", error)
    out = {"as_of": f"{days[-1]:%Y-%m-%d}", "tried": now.timestamp(), "error": error, "flagged": flagged(t, days)}
    NOW.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def _read() -> dict[str, Any]:
    try:
        return json.loads(NOW.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def daily() -> dict[str, Any] | None:
    """Refresh at the first call of each Jakarta day, and RETRY seconds after a read that failed."""
    old, now = _read(), time.time()
    tried = old.get("tried", 0)
    if now - tried < RETRY or (not old.get("error") and datetime.fromtimestamp(tried, JKT).date() == datetime.now(JKT).date()):
        return None
    return refresh()


def lookup(ticker: str, today: date | None = None) -> dict[str, Any] | None:
    """{as_of, known, report, yield_pct} while the stock is flagged, else None. `known`: the day its report went up. `left` counts
    trading days from the one the list was read for: the day of the read, or the next when that day's close is in it. Weekday holidays after
    that count as sessions, so a warning nothing has refreshed ends a day or two early."""
    d = _read()
    row = d.get("flagged", {}).get(ticker.upper())
    if row is None:
        return None
    first = max(datetime.fromtimestamp(d.get("tried", 0), JKT).date(), date.fromisoformat(d["as_of"]) + timedelta(days=1))
    if np.busday_count(first, today or datetime.now(JKT).date()) >= row["left"]:
        return None
    return {"as_of": d["as_of"], **{k: row[k] for k in ("known", "report", "yield_pct")}}

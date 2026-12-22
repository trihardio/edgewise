"""SEC filings for the paper books that trade on them (`lockup_fade.py`, `insider_score.py`), and the New York session calendar.

Everything goes through the project's own page reader (`company_docs._Fetcher`): robots.txt obeyed, one request a second to a site,
its generic name in every request and never a person's. When the SEC refuses, that is an error the book shows; nothing is tried
to get round it.
- www.sec.gov: the list of each day's filings (out at about 22:10 New York time) and the filings themselves.
- data.sec.gov: one company's filing list and the share counts on its report covers, each with its filing date.
"""

from __future__ import annotations

import gzip
import json
import re
import threading
import xml.etree.ElementTree as ET
from datetime import UTC, date, datetime
from functools import lru_cache
from typing import Any, ClassVar
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from pandas.tseries import holiday as hol

from edgewise.research.company_docs import _Fetcher

NY = ZoneInfo("America/New_York")
ARCHIVE = "https://www.sec.gov/Archives/"
ROW = re.compile(r"^(\S.*?)\s{2,}.*?\s(\d+)\s+(\d{4}-?\d\d-?\d\d)\s+(edgar/\S+)\s*$")
_one = threading.Lock()


class _NYSE(hol.AbstractHolidayCalendar):
    rules: ClassVar[list[hol.Holiday]] = [
        hol.Holiday("New Year", month=1, day=1, observance=hol.sunday_to_monday), hol.USMartinLutherKingJr,
        hol.USPresidentsDay, hol.GoodFriday, hol.USMemorialDay,
        hol.Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=hol.nearest_workday),
        hol.Holiday("Independence Day", month=7, day=4, observance=hol.nearest_workday), hol.USLaborDay,
        hol.USThanksgivingDay, hol.Holiday("Christmas", month=12, day=25, observance=hol.nearest_workday)]


@lru_cache(maxsize=1)
def sessions() -> pd.DatetimeIndex:
    """Every regular New York session, past and ahead. shortcut: one-off closures (a storm, a state funeral) are not in it, so a
    hold that spans one ends a session early; add them by hand if that ever matters."""
    days = pd.bdate_range("2009-01-01", "2035-12-31")
    return days.difference(_NYSE().holidays(days[0], days[-1]))


def after(day: Any, n: int = 1) -> pd.Timestamp:
    """The n-th session after `day`; n = 0 is the first session on or after it."""
    s, d = sessions(), pd.Timestamp(day)
    return s[s.searchsorted(d, side="right") + n - 1] if n > 0 else s[s.searchsorted(d) + n]


@lru_cache(maxsize=1)
def _reader() -> _Fetcher:
    return _Fetcher("paper-research-reader/1.0 (one request a second)")


def _get(path: str) -> bytes:
    f = _reader()
    url = path if path.startswith("https:") else ARCHIVE + path
    with _one:
        host = urlparse(url).netloc
        if host == "www.sec.gov" and not f.allowed(url):
            raise RuntimeError("the SEC's robots.txt does not allow this page, or the SEC refused to show it")
        f._wait(host)
        r = f.client.get(url)
    if r.status_code != 200:
        raise RuntimeError(f"the SEC answered {r.status_code} for {urlparse(url).path}")
    return r.content


def _quarter(d: date) -> str:
    return f"{d.year}/QTR{(d.month + 2) // 3}"


def index_days(since: date, upto: date) -> list[date]:
    """Days after `since`, up to `upto`, whose list of filings is out."""
    quarters = {_quarter(d.date()): None for d in pd.date_range(since, upto)}
    found = [x for q in quarters for x in re.findall(r"form\.(\d{8})\.idx", _get(f"edgar/daily-index/{q}/").decode())]
    days = sorted({datetime.strptime(x, "%Y%m%d").date() for x in found})
    return [d for d in days if since < d <= upto]


def rows(text: str, forms: set[str]) -> list[tuple[str, str, str, str]]:
    """(form, company number, day filed, file) of the wanted forms in one of the SEC's lists."""
    out = []
    for line in text.splitlines():
        if (m := ROW.match(line)) and m[1] in forms:
            out.append((m[1], m[2].zfill(10), str(pd.Timestamp(m[3]).date()), m[4]))
    return out


def day_index(day: date, forms: set[str]) -> list[tuple[str, str, str, str]]:
    text = _get(f"edgar/daily-index/{_quarter(day)}/form.{day:%Y%m%d}.idx").decode("latin-1")
    if text.count("edgar/data/") < 100:
        raise RuntimeError(f"the SEC's list for {day} is not complete")
    return rows(text, forms)


def quarter_index(day: date, forms: set[str]) -> list[tuple[str, str, str, str]]:
    return rows(gzip.decompress(_get(f"edgar/full-index/{_quarter(day)}/form.gz")).decode("latin-1"), forms)


def company(cik: str, whole: bool = False) -> dict[str, Any]:
    """{"tickers", "name", "filings": [(form, day filed)]}: the last 1,000 filings of a company, or all of them."""
    d = json.loads(_get(f"https://data.sec.gov/submissions/CIK{cik}.json"))
    pages = [d["filings"]["recent"]] + [json.loads(_get(f"https://data.sec.gov/submissions/{p['name']}"))
                                        for p in d["filings"]["files"] if whole]
    return {"tickers": d.get("tickers") or [], "name": d.get("name") or cik,
            "filings": [x for p in pages for x in zip(p["form"], p["filingDate"], strict=True)]}


@lru_cache(maxsize=1)
def listed(day: date) -> dict[str, list[str]]:
    """Company number -> its tickers in Yahoo's spelling, for every company the SEC knows a ticker for. Read once a `day`."""
    out: dict[str, list[str]] = {}
    for v in json.loads(_get("https://www.sec.gov/files/company_tickers.json")).values():
        out.setdefault(str(v["cik_str"]).zfill(10), []).append(str(v["ticker"]).upper())
    if len(out) < 5000:
        raise RuntimeError(f"the SEC's ticker list has only {len(out)} companies")
    return out


def covers(cik: str) -> list[tuple[str, float]]:
    """(day filed, shares outstanding) from the cover of every report, oldest first. Empty when the company files none."""
    try:
        d = json.loads(_get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/dei/EntityCommonStockSharesOutstanding.json"))
    except RuntimeError as e:
        if "answered 404" in str(e):
            return []
        raise
    best: dict[str, float] = {}
    for x in d["units"].get("shares", []):
        if x["val"] > 1e5 and (pd.Timestamp(x["filed"]) - pd.Timestamp(x["end"])).days < 200:
            best[x["filed"]] = max(best.get(x["filed"], 0.0), float(x["val"]))
    return sorted(best.items())


def shares(cover: list[tuple[str, float]], before: pd.Timestamp) -> float:
    """The latest count filed before that day, or nan."""
    known = [n for d, n in cover if pd.Timestamp(d) < before]
    return known[-1] if known else float("nan")


def purchases(text: str) -> dict[str, Any] | None:
    """The open-market purchases of one Form 4 (code P, not derivatives) added up, or None when it has none."""
    head = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", text)
    body = re.search(r"<ownershipDocument>.*?</ownershipDocument>", text, re.DOTALL)
    if not head or not body:
        raise ValueError("not a Form 4 file")
    root = ET.fromstring(body[0])

    def num(node: ET.Element, path: str) -> float:
        try:
            return float((node.findtext(path) or "").strip())
        except ValueError:
            return float("nan")

    def yes(tag: str) -> bool:
        return any((x.text or "").strip().lower() in ("1", "true") for x in root.iter(tag))

    buys = [(num(t, "transactionAmounts/transactionShares/value"), num(t, "transactionAmounts/transactionPricePerShare/value"),
             num(t, "postTransactionAmounts/sharesOwnedFollowingTransaction/value"), (t.findtext("transactionDate/value") or "")[:10])
            for t in root.iter("nonDerivativeTransaction") if (t.findtext("transactionCoding/transactionCode") or "").strip() == "P"]
    buys = [b for b in buys if b[0] > 0]
    if not buys:
        return None
    sh, px, own = (np.array([b[i] for b in buys]) for i in range(3))
    paid = sh[np.nan_to_num(px) > 0].sum()
    val = float(np.nansum(sh * px))
    dates = [b[3] for b in buys if b[3]] or [""]
    owners = [x.text.strip() for x in root.iter("rptOwnerCik")]
    title = " ".join((x.text or "") for x in root.iter("officerTitle")).upper()
    return {"cik": (root.findtext("issuer/issuerCik") or "").strip().zfill(10),
            "tk": (root.findtext("issuer/issuerTradingSymbol") or "").strip().upper(),
            "ins": owners[0].zfill(10) if len(owners) == 1 else None,  # the lab's table names nobody on a joint filing
            "kd": datetime.strptime(head[1], "%Y%m%d%H%M%S").replace(tzinfo=NY).astimezone(UTC).isoformat(),
            "ed0": min(dates), "ed1": max(dates), "sh": float(sh.sum()),
            "px": val / paid if paid > 0 else float("nan"), "val": val,
            "own": float(np.nanmax(own)) if np.isfinite(own).any() else float("nan"),
            "dir": yes("isDirector"), "off": yes("isOfficer"), "ten": yes("isTenPercentOwner"), "title": title}

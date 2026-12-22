"""IDX event book on paper: buy what the exchange's own notices announce (round 19, lab "events").

One cash account of Rp 100m, long only, 20 equal slots, at most 5% of a stock's 20-day median value. The rule is
`scripts/research/round19/events/idx_book.py`, copied and not changed (tests/test_idx_events.py checks its orders):
- P, accounts plan: a title with "Rencana Penyampaian Laporan Keuangan", the first in 90 days for that stock, when the close
  is over 5% above its 100-day mean and it trades Rp 1bn a day. Sold at the open after a close 25% under the highest close
  since entry, or at the close of session 90.
- S, split plan: the first title in 120 days that names a stock split; Rp 0.5bn a day.
- H, dividend anniversary: a stock that went ex about a year ago with a big dividend, bought 60 days before the date returns.
- S and H are sold at the last close before the split or the ex-date, or at the close of session 60.
`config/round19/idx_events.json` holds each year's version. Without 2025 the reviewed rule loses about 6% a year.

News counts by the exchange's own timestamp: until 08:45 WIB it is for that day's open, later it is for the next session. So
the orders are made in the evening and once more between 08:45 and 09:00, when the night's titles are added. A title the Mac
slept through is bought one session late (reviewed: +36.9% a year against +31.2%); older ones are left alone.

Everything comes from www.idx.id, which answers a plainly named client: titles (GetAnnouncement), cum-dates (GetCalendar)
and, for a split, the last day of the old shares from the filing itself. `idx_events_feed.json`, next to the ledger, keeps
each matching title with the moment it was read, and which rule opened each holding.
"""

from __future__ import annotations

import copy
import io
import json
import logging
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime
from datetime import time as clock
from functools import lru_cache
from typing import Any

import pandas as pd

from edgewise.forwardtest import bot, idx_panel
from edgewise.forwardtest import stock_book as sb
from edgewise.forwardtest.idx_leaders import total_return

log = logging.getLogger(__name__)
CONFIG = json.loads((bot.ROOT / "config/round19/idx_events.json").read_text(encoding="utf-8"))
FILE, FEED = "idx_events.json", "idx_events_feed.json"
SITE = "https://www.idx.id"
WIB = sb.VENUE["idx"]["tz"]
CUT = 8 * 60 + 45                                  # minutes after midnight: news until here is for the same day's open
SLOTS, ADV, TRAIL = 20, 0.05, 0.25
SPLITS = True  # Rassam allowed the split filings on idx.id (2026-12-23); False stops new split buys
CAP = {"P": 90, "S": 60, "H": 60}                  # sessions held at most, the first one included
MIN_VALUE = {"P": 1e9, "S": 5e8, "H": 1e9}
QUIET = {"P": 90, "S": 120}                        # days without such a title before one counts
BEFORE, MAX_YIELD = 60, 0.6                        # H: calendar days before the anniversary; a higher yield is a bad record
HISTORY = 125                                      # days of titles read on the first run, to know which are first
PAGE = 1000
PLAN = "rencana penyampaian laporan keuangan"
SPLIT = re.compile(r"stock ?split|pemecahan (?:nilai nominal )?saham|pemecahan nilai nominal|perubahan nominal saham")
NOT_SPLIT = re.compile(r"reverse|penggabungan")
NOT_STOCK = re.compile(r"structured warrant|registrasi pemegang efek|nilai aktiva bersih|unit penyertaan|etf|liquidity provider")
MONTHS = {m: i for i, names in enumerate(("januari january", "februari february", "maret march", "april", "mei may", "juni june",
                                          "juli july", "agustus august", "september", "oktober october", "november",
                                          "desember december"), 1) for m in names.split()}
# the exchange's form puts the date before the words; a company's own letter puts it after
LAST_OLD = (re.compile(r"(\d{1,2}) (\w+) (20\d\d)\s+tanggal akhir perdagangan saham dengan nilai nominal lama",
                       re.IGNORECASE),
            re.compile(r"akhir\s+perdagangan(?:\s+saham)?\s+dengan\s+nilai\s+nominal\s+lama\D{0,200}?"
                       r"(\d{1,2}) (\w+)(?: / \w+)? (20\d\d)", re.IGNORECASE))
WHY = {"P": "announced its accounts plan while trending up", "S": "announced a stock split",
       "H": "last year's big dividend comes round again"}
BLANK: dict[str, Any] = {"upto": None, "titles": {}, "opened": {}, "through": None, "topped": None}
_wait = 0.0                                        # the next try of a failed look before the open


# ── the exchange's site ──
def _get(path: str, **params: Any) -> bytes:
    url = f"{SITE}{path}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=60) as r:
        return r.read()


def kind(title: str) -> str | None:
    if NOT_STOCK.search(title):
        return None
    if PLAN in title:
        return "P"
    return "S" if SPLIT.search(title) and not NOT_SPLIT.search(title) else None


def titles(a: pd.Timestamp, b: pd.Timestamp) -> dict[str, dict[str, Any]]:
    """The P and S titles published from day `a` to day `b`, by the exchange's id. Raises when a page is missing."""
    seen: set[str] = set()
    out, page, total = {}, 0, None
    while total is None or len(seen) < total:
        got = json.loads(_get("/primary/ListedCompany/GetAnnouncement", kodeEmiten="", emitenType="*", indexFrom=page, pageSize=PAGE,
                              dateFrom=f"{a:%Y%m%d}", dateTo=f"{b:%Y%m%d}", lang="id", keyword=""))
        total = int(got["ResultCount"]) if total is None else total  # titles that arrive between two pages wait for the next look
        fresh = {r["pengumuman"]["Id2"]: r for r in got["Replies"] if r["pengumuman"]["Id2"] not in seen}
        if not fresh and len(seen) < total:
            raise RuntimeError(f"idx.id gave {len(seen)} of {total} titles")
        for i, r in fresh.items():
            p = r["pengumuman"]
            k = kind(" ".join((p["JudulPengumuman"] or "").lower().split()))
            code = (p["Kode_Emiten"] or "").strip()[:4]
            if k and code:
                out[i] = {"t": p["TglPengumuman"], "code": code, "k": k, "title": " ".join(p["JudulPengumuman"].split()),
                          "files": [x["FullSavePath"] for x in r.get("attachments") or [] if x.get("FullSavePath")] if k == "S" else []}
        seen |= set(fresh)
        page += 1
        time.sleep(0.5)
    return out


def refresh(feed: dict[str, Any], now: float) -> None:
    """Read the titles since the last look, that day included. On the first run the past is only history: `got` stays 0."""
    today = pd.Timestamp(datetime.fromtimestamp(now, WIB).date())
    first = feed["upto"] is None
    a = today - pd.Timedelta(days=HISTORY) if first else pd.Timestamp(feed["upto"])
    new: dict[str, Any] = {}
    while a <= today:
        b = min(a + pd.Timedelta(days=30), today)
        new |= titles(a, b)
        a = b + pd.Timedelta(days=1)
    for i, x in new.items():
        feed["titles"].setdefault(i, x | {"got": 0.0 if first else now})
    feed["upto"] = today.date().isoformat()


def cum_dates(months: set[str]) -> dict[str, list[str]]:
    """{code: last days with the dividend} from the exchange's calendar, for months like "202612"."""
    out: dict[str, list[str]] = {}
    for m in sorted(months):
        for x in json.loads(_get("/primary/Home/GetCalendar", range="m", date=f"{m}01"))["Results"]:
            words = str(x["description"]).lower()
            if "tanggal cum" in words and "dividen" in words:
                out.setdefault(x["title"].strip(), []).append(x["start"][:10])
    return out


def last_old(text: str) -> str | None:
    """The last day the old shares trade, as a split filing states it."""
    for rx in LAST_OLD:
        for d, m, y in rx.findall(text):
            if m.lower() in MONTHS:
                return f"{y}-{MONTHS[m.lower()]:02d}-{int(d):02d}"
    return None


def _pdf(url: str) -> str:
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(io.BytesIO(_get(urllib.parse.quote(urllib.parse.urlsplit(url).path))))
    try:
        return "\n".join(pdf[i].get_textpage().get_text_range() for i in range(min(len(pdf), 12)))
    finally:
        pdf.close()


def split_day(feed: dict[str, Any], code: str, since: str) -> str | None:
    """The last day of the old shares, from the newest split filing that says it. Each filing is read once."""
    rows = [x for x in feed["titles"].values() if x["code"] == code and x["k"] == "S" and x["t"] >= since]
    for x in sorted(rows, key=lambda r: r["t"], reverse=True):
        if "last_old" not in x:
            found = None
            for url in x["files"][:4]:
                if url.lower().endswith(".pdf"):
                    found = last_old(_pdf(url))
                    time.sleep(0.5)
                if found:
                    break
            x["last_old"] = found
        if x["last_old"]:
            return x["last_old"]
    return None


# ── the rule ──
def opens_for(t: str) -> pd.Timestamp:
    """The first day whose open may trade on a title of this time (it need not be a session)."""
    at = pd.Timestamp(t)
    return at.normalize() + pd.Timedelta(days=0 if 0 < at.hour * 60 + at.minute < CUT else 1)


def fresh_titles(feed: dict[str, Any], prev: pd.Timestamp, session: pd.Timestamp, ahead: pd.Timestamp) -> list[tuple[str, str, bool]]:
    """(kind, code, late) of the first titles that open on `ahead`, and of those for `session` that were read after its open."""
    opened = session.tz_localize(WIB).timestamp() + 9 * 3600
    out = []
    for k, quiet in QUIET.items():
        last: dict[str, pd.Timestamp] = {}
        for x in sorted((x for x in feed["titles"].values() if x["k"] == k), key=lambda r: r["t"]):
            t, before, day = pd.Timestamp(x["t"]), last.get(x["code"]), opens_for(x["t"])
            last[x["code"]] = t
            if before is not None and t - before < pd.Timedelta(days=quiet):
                continue
            late = prev < day <= session and x["got"] > opened
            if session < day <= ahead or late:
                out.append((k, x["code"], late))
    return out


def features(p: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """What the rule knows at each close, sessions x stocks."""
    m = total_return(p)
    C = m["C"].ffill()
    value = (m["R"] * m["V"]).fillna(0).rolling(20, min_periods=1).median()
    liquid = C.pct_change(fill_method=None).clip(-0.35, 0.35).where(value.shift(1) > 1e9).mean(axis=1).fillna(0)
    index = (1 + liquid).cumprod()
    return {"C": C, "R": m["R"].ffill(), "value": value, "above": C / C.rolling(100, min_periods=40).mean() - 1,
            "gate": index > index.rolling(100).mean(), "div": p["div"], "split": p["split"]}


def anniversaries(f: dict[str, Any], ahead: pd.Timestamp, least: float, through: str | None) -> list[tuple[str, bool]]:
    """(ticker, late) of the big dividends whose anniversary is 60 days off at the open of `ahead`.

    `through`: the day the last orders were made for. One that fell due for the closed session after it is late."""
    D = f["R"].index
    days = D.append(pd.DatetimeIndex([ahead]))
    rows = []
    paid = f["div"].stack()
    for (ex, s), a in paid[paid > 0].items():
        t = ex + pd.Timedelta(days=364 - BEFORE)
        i = int(days.searchsorted(t, "left"))
        if not 25 <= i < len(days) or days[i] - t > pd.Timedelta(days=20):
            continue
        price = f["R"][s].iloc[i - 1]
        if price > 0 and least <= a / price <= MAX_YIELD and f["value"][s].iloc[i - 1] >= MIN_VALUE["H"]:
            rows.append((s, i, t))
    z = pd.DataFrame(rows, columns=["s", "i", "t"]).sort_values(["s", "i"])
    z = z[~((z["s"] == z["s"].shift()) & (z["i"] - z["i"].shift() < 30))]
    z["late"] = (z["i"] == len(D) - 1) & (z["t"] > pd.Timestamp(through or ahead))
    z = z[z["late"] | (z["i"] == len(D))]
    return list(zip(z["s"], z["late"].astype(bool), strict=True))


@lru_cache(maxsize=1)
def _session(session: pd.Timestamp) -> dict[str, Any]:
    return features(idx_panel.load(session))


def orders(f: dict[str, Any], L: dict[str, Any], feed: dict[str, Any], ahead: pd.Timestamp) -> list[dict[str, Any]]:
    """Sales first, then the new events: accounts plans, splits, anniversaries. `ahead`: the day of the next open."""
    D, next_day = f["R"].index, ahead.date().isoformat()
    rule = CONFIG[str(max(int(y) for y in CONFIG if y.isdigit() and int(y) <= ahead.year))]
    session = D[-1]
    out: list[dict[str, Any]] = []
    cum: dict[str, list[str]] | None = None

    def dividend(code: str, since: str) -> bool:
        nonlocal cum
        if cum is None:
            cum = cum_dates({f"{session:%Y%m}", f"{ahead:%Y%m}"})
        return any(since <= d <= next_day for d in cum.get(code, []))

    leaving = {o["sym"] for o in L["orders"] if o.get("waits")}
    for s, p in L["positions"].items():
        if s in leaving or s not in f["C"]:
            continue
        k, day = feed["opened"][s], pd.Timestamp(p["day"])
        held = D >= day
        if k == "P":
            C = f["C"][s]
            paid = p["entry"] * C[held].iloc[0] / f["R"][s][held].iloc[0]  # the price paid, on the scale of C
            if C.iloc[-1] < max(paid, C[held].max()) * (1 - TRAIL):
                out.append({"sym": s, "sell": 1.0, "at": "open", "why": "closed 25% under its best close"})
                continue
        why = None
        if held.sum() >= CAP[k] - 1:
            why = f"held {CAP[k]} sessions"
        elif k == "H" and dividend(s[:4], p["day"]):
            why = "last day before the ex-date"
        elif k == "S" and ((split_day(feed, s[:4], str((day - pd.Timedelta(days=10)).date())) or "9") <= next_day
                           or f["split"][s][held].gt(0).any()):
            why = "last day before the split"
        if why:
            out.append({"sym": s, "sell": 1.0, "at": "close", "why": why})
    found = [(k, f"{c}.JK", late) for k, c, late in fresh_titles(feed, D[-2], session, ahead)]
    found += [("H", s, late) for s, late in anniversaries(f, ahead, rule["yield"], feed["through"])]
    busy = set(L["positions"]) | leaving
    for k, s, late in found:
        if k == "S" and not SPLITS:
            continue
        if s in busy or s not in f["value"] or not f["value"][s].iloc[-1] >= MIN_VALUE[k]:
            continue
        if k == "P" and not (f["above"][s].iloc[-1] > rule["plan_above"] and (f["gate"].iloc[-1] or not rule["plan_gate"])):
            continue
        if k == "H" and dividend(s[:4], next_day):
            continue
        if k == "S" and (split_day(feed, s[:4], str((session - pd.Timedelta(days=10)).date())) or "9") <= next_day:
            continue
        busy.add(s)
        feed["opened"][s] = k
        out.append({"sym": s, "buy": 1 / SLOTS, "max_value": float(ADV * f["value"][s].iloc[-1]), "slots": SLOTS, "at": "open",
                    "why": WHY[k] + (", read one session late" if late else "")})
    feed["through"] = next_day
    return out


# ── the account ──
def _feed() -> dict[str, Any]:
    return copy.deepcopy(BLANK) | bot._read(FEED, {}, "idx")


def decide(session: pd.Timestamp, L: dict[str, Any]) -> list[dict[str, Any]]:
    feed = _feed()
    refresh(feed, time.time())
    ahead = pd.Timestamp(datetime.fromtimestamp(sb.next_open(BOOK, session), WIB).date())
    out = orders(_session(session), L, feed, ahead)
    bot._write(FEED, feed, "idx")
    return out


BOOK = sb.Book(rule="idx-event-book", file=FILE, venue="idx", tier="MOONSHOT", halt_pct=30, equity0=100_000_000, decide=decide,
               tested={"year_pct": 32.5, "sharpe": 1.88, "max_drawdown_pct": 24.3,
                       "window": "2024-01 to 2026-12-21, settings chosen each January; without 2025 it loses 5.8% a year"})


def top_up(now: float) -> None:
    """Between 08:45 and the open: add the orders of the titles that came after the evening's look."""
    global _wait
    at = datetime.fromtimestamp(now, WIB)
    today = at.date().isoformat()
    if not clock(8, 45, 30) <= at.time() < clock(8, 59) or at.weekday() >= 5 or now < _wait or not bot.settings("idx")["running"]:
        return
    old, feed = copy.deepcopy(sb.BLANK) | bot._read(FILE, {}, "idx"), _feed()
    due = sb.session_due(BOOK, now)
    # only on orders made for this very open: after a holiday, or without last night's bars, they are for another session
    if not old["since"] or old["killed"] or old["last"] != due.date().isoformat() or feed["topped"] == today or bot.lid_closed():
        return
    try:
        refresh(feed, now)
        new = orders(_session(due), copy.deepcopy(old), feed, pd.Timestamp(today))
    except Exception:  # the evening's orders stand
        log.exception("idx event book: the look before the open failed")
        _wait = now + 60
        return
    asked = {o["sym"] for o in old["orders"]}
    with bot._lock("idx") as got:
        if not got or copy.deepcopy(sb.BLANK) | bot._read(FILE, {}, "idx") != old:
            return
        bot._write(FEED, feed | {"topped": today}, "idx")
        if more := [o for o in new if o["sym"] not in asked]:
            bot._write(FILE, old | {"orders": old["orders"] + more, "made": now}, "idx")


def tick(now: float | None = None) -> None:
    now = time.time() if now is None else now
    sb.tick(BOOK, now)
    top_up(now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)

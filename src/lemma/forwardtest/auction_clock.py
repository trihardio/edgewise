"""Auction Clock on paper (round 21, lab calendar_money): TLT short into every long US Treasury auction, long after it and at the month end.

Dealers make room for each 10, 20 and 30-year auction, so long Treasuries sag into it and recover after; index funds buy longer bonds at the
month end. The rule, copied from the reviewer's `rebuild.py` (tests/test_auction_clock.py checks weights and returns against it):
- A version is [u, v, k, refunding, tips]. Short from the close u + 1 sessions before an auction, never before the first close after its
  announcement, to the close of the auction day. Long for the v sessions after it and the last k sessions of the month (`refunding`: only
  in February, May, August and November). `tips`: inflation-linked auctions count too. Short wins where the two clash.
- 216 versions; each January the 20 best by Sharpe over bills on all earlier years are held in equal parts for that year. The choices are in
  config/round21/auction_clock.json, made by `scripts/research/round21/wire_auction_clock.py`. A year without a choice raises an error.
- TLT trades at the close, 0.05% a side, only when its weight is off by more than 5 points. What is not in TLT, long or short, earns the
  T-bill rate; a short earns nothing on its proceeds, pays 0.5% a year for the loan of the shares, and pays TLT's dividends.

Half a day late costs half the return (5.1% a year against 10.0%), so an order counts only when it was made 15 minutes before the close.
Auction dates are the Treasury's own schedule, renewed four times a year. A date it moves in between (a state funeral) is seen only then.
`stock_book` cannot sell short or pay interest, so the trades are here; its splits, dividends, marks, stop rule and dates are used as they are.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import os
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
SYM, BILLS = "TLT", "^IRX"
CONFIG = bot.ROOT / "config/round21/auction_clock.json"
CACHE = bot.ROOT / "data/cache/auction_clock/schedule.json"
URL = "https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.xml"
FEE, BORROW, BAND = 0.0005, 0.005, 0.05
REREAD, KEEP = 12 * 3600, 7 * 86_400  # seconds: read the schedule again after; live on the saved copy when the site fails, at most
OLDEST = 105                          # days since the schedule's first day: a new one comes every 13 or 14 weeks


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def versions(year: int) -> list[list[int]]:
    """The January choice for this year. There is no fallback: last year's versions are not the tested rule."""
    if not (got := config()["picks"].get(str(year))):
        raise RuntimeError(f"no versions chosen for {year}: run scripts/research/round21/wire_auction_clock.py")
    return got


# ── the auctions ──
def parse(xml: bytes) -> dict[str, Any]:
    """The 10, 20 and 30-year auctions of the Treasury's file: [announced, auctioned, years, inflation-linked]. A reopening is sold as
    `9-Year 10-Month` and counts as a 10-year."""
    root, rows = ET.fromstring(xml), []
    for e in root.iter("AuctionCalendarDate"):
        x = {c.tag: (c.text or "").strip() for c in e}
        if "HolidayName" in x:  # the list has the holidays too
            continue
        m = re.match(r"(?:(\d+)-Year)?\s*(?:(\d+)-Month)?", x["SecurityTermWeekYear"])
        years = round(int(m[1] or 0) + int(m[2] or 0) / 12) if m else 0
        if years in (10, 20, 30):
            days = [str(pd.Timestamp(x[k]).date()) for k in ("AnnouncementDate", "AuctionDate")]  # a missing date raises here
            rows.append([*days, years, x["TIPS"] == "Y"])
    return {"start": root.findtext("StartDate", ""), "end": root.findtext("EndDate", ""), "rows": sorted(rows, key=lambda r: r[1])}


def _download() -> bytes:
    f = uf._reader()
    if not f.allowed(URL):
        raise RuntimeError("the Treasury's robots.txt does not allow the auction schedule, or it could not be read")
    r = f.client.get(URL)
    if r.status_code != 200:
        raise RuntimeError(f"the Treasury answered {r.status_code} for the auction schedule")
    return r.content


def schedule(now: float) -> dict[str, Any]:
    """The schedule, read again twice a day at most. Auctions from before a new file's first day are kept from the older one."""
    old = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else None
    if old and 0 <= now - old["read"] < REREAD:
        return old
    try:
        new = parse(_download())
    except Exception:
        if old and 0 <= now - old["read"] < KEEP:
            log.warning("auction schedule not read, the copy of %s is used", old["read"], exc_info=True)
            return old
        raise
    new |= {"read": now, "since": new["start"]}
    if old and old["since"] < new["start"] <= old["end"]:
        new |= {"since": old["since"], "rows": [r for r in old["rows"] if r[1] < new["start"]] + new["rows"]}
    check(new, uf.after(pd.Timestamp(now, unit="s").normalize()))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps(new), encoding="utf-8")
    os.replace(tmp, CACHE)
    return new


def check(s: dict[str, Any], day: pd.Timestamp) -> None:
    """Does the schedule cover this day: the auctions just before it, the month after it, and is it the newest one?"""
    month = str((day + pd.Timedelta(days=31)).date())
    if not s["start"] or not s["end"] or s["end"] < month or not any(str(day.date()) <= r[1] <= month for r in s["rows"]):
        raise RuntimeError(f"the Treasury's auction schedule ({s['start']} to {s['end']}) does not cover the month to {month}")
    if (day - pd.Timestamp(s["start"])).days > OLDEST:
        raise RuntimeError(f"the Treasury's auction schedule is old: it starts on {s['start']}")
    if s["since"] > str((day - pd.Timedelta(days=12)).date()):
        raise RuntimeError(f"the auctions before {s['since']} are missing, and positions still depend on them")


# ── the rule ──
def weights(days: pd.DatetimeIndex, auctions: list[list[Any]], picks: list[list[int]]) -> np.ndarray:
    """Versions x days: -1, 0 or 1, held from the close before the day to its close. `days` are whole months of sessions."""
    left = pd.Series(1, index=days).groupby(days.to_period("M")).transform(lambda x: np.arange(len(x), 0, -1)).to_numpy()
    spots = [(days.searchsorted(pd.Timestamp(ann)), days.searchsorted(pd.Timestamp(auc)), tips)
             for ann, auc, _, tips in auctions if days[0] <= pd.Timestamp(auc) <= days[-1]]
    out = np.zeros((len(picks), len(days)))
    for row, (u, v, k, refunding, tips) in zip(out, picks, strict=True):
        row[(left <= k) & (np.isin(days.month, (2, 5, 8, 11)) if refunding else True)] = 1
        mine = [(n, a) for n, a, linked in spots if tips or not linked]
        for _, a in mine:
            row[a + 1:a + 1 + v] = 1
        for n, a in mine:
            row[max(a - u, n + 1):a + 1] = -1
    return out


def target(day: pd.Timestamp, auctions: list[list[Any]]) -> tuple[float, int, int]:
    """TLT's share of the account over this session, and how many versions are long and short."""
    s, month = uf.sessions(), day.to_period("M")
    days = s[(s >= (month - 1).start_time) & (s < (month + 2).start_time)]
    w = weights(days, auctions, versions(day.year))[:, days.get_loc(day)]
    return float(w.mean()), int((w > 0).sum()), int((w < 0).sum())


# ── the account ──
def move(L: dict[str, Any], d: float, px: float, day: str, why: str) -> None:
    """Buy (d > 0) or sell d shares at the close. `got` adds up all the money of the position, `paid` what was put in; at zero it is over."""
    fee = abs(d) * px * FEE
    p = L["positions"].setdefault(SYM, {"qty": 0.0, "paid": 0.0, "got": 0.0, "day": day, "stop": None, "open": px, "entry": px, "price": px})
    L["cash"] -= d * px + fee
    p["got"] -= d * px + fee
    if d * p["qty"] >= 0:
        p["entry"] = round((abs(p["qty"]) * p["entry"] + abs(d) * px) / (abs(p["qty"]) + abs(d)), 4)
        p["paid"] += abs(d) * px
    side = "long" if p["qty"] > 0 else "short"
    p["qty"] += d
    if abs(p["qty"]) < 1e-9:
        L["trades"].append({"sym": SYM, "side": side, "opened": p["day"], "closed": day, "entry": p["entry"], "exit": round(px, 4),
                            "pnl": round(p["got"], 2), "ret_pct": round(100 * p["got"] / p["paid"], 2), "why": why})
        del L["positions"][SYM]


def trade(L: dict[str, Any], px: float, to: float, day: str, stopped: bool) -> None:
    """Bring TLT to its weight at the close, in whole shares, when it is off by more than 5 points. A stop sells whatever is there."""
    worth, held = L["equity"], L["positions"].get(SYM, {}).get("qty", 0.0)
    if not stopped and abs(to - held * px / worth) <= BAND:
        return
    want = math.trunc(min(to * worth, worth - FEE * abs(to * worth - held * px)) / px)  # no loan for the costs of a full position
    if held * want < 0:
        move(L, -held, px, day, "the clock turned")
        held = 0.0
    if want != held:
        move(L, want - held, px, day, "stop rule" if stopped else "the window ended")


def play(L: dict[str, Any], bar: pd.Series, bill: float, day: str) -> None:
    """One session on a real bar: interest and the share loan on what was held since the last close, dividends, the mark, then the trade."""
    before, plan, stopped = L["equity"], L["plan"], bool(L["killed"])
    value = sum(p["qty"] * p["price"] for p in L["positions"].values())
    L["cash"] += (before - abs(value)) * bill - max(0.0, -value) * BORROW / 252
    L["orders"], L["plan"] = [], None
    sb.play(CLOCK, L, {SYM: bar}, day)
    if plan or stopped:
        trade(L, float(bar["close"]), 0.0 if stopped else plan["to"], day, stopped)
    L["equity"] = L["cash"] + sum(p["qty"] * p["price"] for p in L["positions"].values())
    for p in L["positions"].values():
        p["weight"] = round(p["qty"] * p["price"] / L["equity"], 4)
    L["days"][-1] |= {"equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4), "names": len(L["positions"]),
                      "invested": round(1 - L["cash"] / L["equity"], 4)}


def interest(rate_pct: float, days: int) -> float:
    """What a 13-week bill quoted at this discount rate pays over so many calendar days."""
    d = rate_pct / 100
    return d / (1 - d * 91 / 360) * days / 360


def session(now: float) -> pd.Timestamp:
    """The last real session whose bar is complete: a holiday must not hide the plan for the day after it."""
    s = uf.sessions()
    return s[s.searchsorted(sb.session_due(CLOCK, now), side="right") - 1]


def deadline(day: pd.Timestamp) -> float:
    """15 minutes before that session's close, when closing orders must be in."""
    return datetime.combine(day.date(), sb.closing("us", day.date()), sb.VENUE["us"]["tz"]).timestamp() - 900


def decide(due: pd.Timestamp, now: float) -> dict[str, Any]:
    """After this session: the weight to hold from the next close to the one after it."""
    at, day = uf.after(due), uf.after(due, 2)
    s = schedule(now)
    check(s, day)
    to, long, short = target(day, s["rows"])
    nxt = next(r for r in s["rows"] if r[1] >= str(day.date()))
    return {"at": str(at.date()), "for": str(day.date()), "to": round(to, 4),
            "why": f"{long} of {len(versions(day.year))} versions long, {short} short; next auction {nxt[2]}-year on {nxt[1]}"}


def advance(L: dict[str, Any], now: float) -> None:
    """Play every new session, then plan the next close while it is still ahead."""
    due = session(now)
    if L["cash"] is None:
        L["cash"] = L["equity"] = L["peak"] = CLOCK.equity0
    since = pd.Timestamp(L["last"] or due)
    frames = sb.yahoo([SYM, BILLS], since)
    if SYM not in frames or BILLS not in frames or due not in frames[SYM].index:
        raise RuntimeError(f"no {SYM} bar or T-bill rate for {due.date()} yet")
    bars, bills = frames[SYM], frames[BILLS]["close"]
    if L["since"]:
        for d in bars.index[(bars.index > since) & (bars.index <= due)]:
            rate = float(bills[bills.index < d].iloc[-1])
            play(L, bars.loc[d], interest(rate, (d - bars.index[bars.index < d][-1]).days), str(d.date()))
    L["checked"] = str(due.date())
    if L["killed"]:
        L["orders"] = [{"sym": s, "at": "close", "to": 0.0, "why": "stop rule"} for s in L["positions"]]
        return
    closes = deadline(uf.after(due))
    if now < closes:
        plan = decide(due, now)
    if now >= closes or (time.time() >= closes and now > time.time() - 86_400):  # the Mac slept through it: too late for this close
        L["late"] += 1
        return
    L |= {"plan": plan, "since": L["since"] or now, "last": L["last"] or str(due.date()), "made": now}
    if abs(plan["to"] - L["positions"].get(SYM, {}).get("weight", 0.0)) > BAND:
        L["orders"] = [{"sym": SYM, "at": "close", "to": plan["to"], "why": plan["why"]}]


BLANK = sb.BLANK | {"plan": None}
CLOCK = sb.Book(rule="us-auction-clock", file="auction_clock.json", venue="us", decide=lambda day, ledger: [], tier="WIN", equity0=100_000.0,
                until="close", halt_pct=21,  # 1.25 x 16.8, as in round 19
                tested={"year_pct": 10.0, "sharpe": 0.87, "max_drawdown_pct": 16.8, "window": "2008 to 2026-12-21",
                        "note": "7.2% a year since 2022, when bills paid 4.2%"})


def tick(now: float | None = None) -> None:
    """`stock_book.tick` with this module's own account."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = copy.deepcopy(BLANK) | bot._read(CLOCK.file, {})
    if sb.L_done(old) or t < old["next_try"] or old["checked"] == str(session(t).date()) or bot.lid_closed():
        return
    new = copy.deepcopy(old)
    try:
        advance(new, t)
        new["error"], new["next_try"] = None, 0.0
    except Exception as e:  # shown on the ledger and tried again; the account stays as it was
        log.exception("auction clock paper job failed")
        new = old | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": t + sb.RETRY}
    with bot._lock() as got:
        if got and copy.deepcopy(BLANK) | bot._read(CLOCK.file, {}) == old:
            bot._write(CLOCK.file, new)


def status() -> dict[str, Any]:
    s = sb.status(CLOCK)
    return s | {"positions": [p | {"side": "long" if p["qty"] > 0 else "short"} for p in s["positions"]]}

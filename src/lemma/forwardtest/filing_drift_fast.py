"""Filing Drift at the first auction, on paper (round 21, lab filing_drift_2): the same picks as `filing_drift.py`, bought hours or a day sooner.

Two accounts with the same stocks. The second also sells IWM short, for as much as it has in stocks, while small companies trail the S&P.
- Clock: the SEC's time of acceptance plus 30 minutes. Accepted by 9:00 New York on a session: that day's open. By 15:25: that day's close.
  Later: the next open. No trade that day: the next close with one, up to three sessions later, else left. All prices in the score are
  from the last close before the fill.
- Score, cut, size and hold are the live book's: its 12 models, over 0.98, $50m to $300m, $2+, half-spread under 1.5%, twenty places,
  21 sessions. The lab refitted the models on the new fills and kept only their scores, so this is the reviewer's simple form with the
  models of round 20, not his blend of five versions. In his simulator: 26.6% a year, Sharpe 1.90, worst fall 18%.
- Hedge: his January pick for 2026 and 2027, short 100% of the invested part while IWM is behind SPY over 126 sessions. He changed the short
  at the close it was decided on; here that is the next open. The simple form then makes 21.6% a year, Sharpe 1.80, worst fall 17%.
  Since 25 December 2026 the short pays 1.5% a year for the loan of the shares, not 0.3%: about 0.3 points a year less.
- `tested` is this simple form on round 22's table with the dead companies in, the short at 1.5% and changed at the next open
  (scripts/research/round22/wire_filing_drift_fresh.py).

Where the reports come from: the SEC's feed of the last 200 filings with figures, read every 10 minutes. Reports of 15:25 to 17:30 are not
read here: the live book scores them that evening with the same prices, and its picks are used. The earlier ones it reads again at night.

The reviewer: the opening price decides it. At three half-spreads the gain over the old fill is gone. So the bid and ask of the first
minutes after the open are written beside each fill (`quote`), and charged when they are real; else the tested estimate is charged.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import replace
from datetime import UTC, datetime
from datetime import time as clock
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift as fd
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_discount as ud
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
PICKS = bot.ROOT / "config/round21/filing_drift_fast.json"
CACHE = bot.ROOT / "data/cache/filing_drift_fast"  # scan.json: the reports seen, the picks, the quotes, what was missed
FEED = "edgar/usgaap.rss.xml"
NS = "{https://www.sec.gov/Archives/edgar}"
POLL, RETRY, BITE = 600, 300, 20  # seconds: the SEC renews the feed every 10 minutes; before a second try, then 10, 15 minutes more; of reading a tick may take
FEE = 0.0005                      # of every change of the short; a year on it costs fd.IWM_LOAN
KEEP = 20                         # days a report, a quote and a miss are kept
EMPTY: dict[str, Any] = {"polled": 0.0, "newest": None, "evening": None, "reports": {}, "picks": [], "quotes": {}, "missed": [], "gaps": [],
                         "until": 0.0, "error": None}


# ── the clock ──
def deadline(session: pd.Timestamp, how: str) -> float:
    """The last moment for an order: 9:28 for the open, ten minutes before the close for the close."""
    if how == "open":
        return datetime.combine(session.date(), clock(9, 28), uf.NY).timestamp()
    return fd.closes(session) - 600


def cut(session: pd.Timestamp) -> float:
    """A report accepted from here on (15:25, or 12:25 before a holiday) is bought at the next open."""
    return fd.closes(session) - 2100


def fill(accepted: pd.Timestamp) -> tuple[pd.Timestamp, str]:
    """The first auction half an hour after the SEC accepted a report, `accepted` in New York time without a zone."""
    day = uf.after(accepted.normalize(), 0)
    if day > accepted.normalize() or accepted.time() <= clock(9):
        return day, "open"
    if accepted.tz_localize(uf.NY).timestamp() < cut(day):
        return day, "close"
    return uf.after(day), "open"


def need(year: int) -> dict[str, Any]:
    """The hedge picked for that year. A year without a pick or without models stops here."""
    got = json.loads(PICKS.read_text(encoding="utf-8"))["hedge"].get(str(year))
    if not got or not (fd.CONFIG / f"filing_drift_{year}.npz").exists():
        raise RuntimeError(f"no models or no hedge picked for {year}: run wire_filing_drift.py and wire_filing_drift_fast.py")
    return got


# ── the scan ──
def load(where: Path | None = None) -> dict[str, Any]:
    try:
        return copy.deepcopy(EMPTY) | json.loads(((where or CACHE) / "scan.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return copy.deepcopy(EMPTY)


def save(S: dict[str, Any], where: Path | None = None) -> None:
    where = where or CACHE
    where.mkdir(parents=True, exist_ok=True)
    tmp = where / "scan.tmp"
    tmp.write_text(json.dumps(S, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, where / "scan.json")


def miss(S: dict[str, Any], day: str, what: str, why: str) -> None:
    log.warning("filing drift, first auction: missed %s: %s", what, why)
    S["missed"].append({"day": day, "what": what, "why": why})


def read_feed(S: dict[str, Any], now: float) -> None:
    """New 10-Q and 10-K reports with their second of acceptance. A hole between two readings is written down."""
    if now < S["polled"] + POLL:
        return
    items = [{k: x.findtext(f"{NS}xbrlFiling/{NS}{k}") for k in ("formType", "cikNumber", "accessionNumber", "acceptanceDatetime", "filingDate")}
             for x in ET.fromstring(uf._get(FEED)).iter("item")]
    if len(items) < 100 or not all(x["acceptanceDatetime"] for x in items):
        raise RuntimeError(f"the SEC's feed has only {len(items)} filings, or some without a time")
    times = [x["acceptanceDatetime"] for x in items]
    first = S["newest"] is None
    if not first and min(times) > S["newest"]:
        S["gaps"].append([S["newest"], min(times)])
        log.warning("filing drift, first auction: filings from %s to %s were not seen", S["newest"], min(times))
    for x in items:
        if x["formType"] not in fd.FORMS or x["accessionNumber"] in S["reports"]:
            continue
        at, filed = pd.Timestamp(x["acceptanceDatetime"]), pd.to_datetime(x["filingDate"], format="%m/%d/%Y")
        session, how = fill(at)
        # filed the same day but bought the next: the live book scores it this evening on the same prices
        state = "evening" if at.normalize() == filed and uf.after(filed, 0) == filed < session else "wait"
        if state == "wait" and now >= deadline(session, how):
            state = "past"
            if not first:
                miss(S, str(session.date()), x["cikNumber"], "the report was seen after its auction")
        S["reports"][x["accessionNumber"]] = {"cik": x["cikNumber"].zfill(10), "at": str(at), "filed": str(filed.date()), "session": str(session.date()),
                                              "how": how, "state": state, "next": 0.0}
    S["polled"], S["newest"] = now, max(times if first else [*times, S["newest"]])


def pick(S: dict[str, Any], sym: str, cik: str, at: pd.Timestamp, r: dict[str, Any], now: float) -> None:
    session, how = fill(at)
    S["picks"].append({"sym": sym, "cik": cik, "session": str(session.date()), "at": how, "score": round(r["score"], 4), "half": round(r["half"], 5),
                       "accepted": str(at), "made": now, "why": r["why"]})


def accepted(S: dict[str, Any], cik: str, day: str) -> pd.Timestamp:
    """When the SEC accepted the report a company filed on `day`: from the feed, or else from the company's list."""
    for r in S["reports"].values():
        if r["cik"] == cik and r["filed"] == day:
            return pd.Timestamp(r["at"])
    d = json.loads(uf._get(f"https://data.sec.gov/submissions/CIK{cik}.json"))["filings"]["recent"]
    got = [t for f, x, t in zip(d["form"], d["filingDate"], d["acceptanceDateTime"], strict=True) if f in fd.FORMS and x == day]
    if not got:
        raise RuntimeError(f"no time of acceptance for the report of company {cik} on {day}")
    return pd.Timestamp(min(got)).tz_convert(uf.NY).tz_localize(None)


def evening(S: dict[str, Any], now: float, stop: float) -> None:
    """The live book's picks of the last session: the reports accepted after 15:25, for the next open."""
    due = uf.sessions()[uf.sessions().searchsorted(sb.session_due(PLAIN, now), side="right") - 1]
    day, entry = str(due.date()), uf.after(due)
    if S["evening"] == day:
        return
    if now >= deadline(entry, "open"):
        if S["evening"]:
            miss(S, str(entry.date()), f"the evening list of {day}", "the live book had not read it before the open")
        S["evening"] = day
        return
    if now < fd.closes(due) + fd.BOOK.ready * 3600:
        return
    if sb.L_done(copy.deepcopy(fd.BLANK) | bot._read(fd.BOOK.file, {})) and not fd.collect(due, stop):  # it has stopped for good: read them for it
        return
    state = fd.memory()[1]
    if state["through"] < day:
        return
    new = [(p, accepted(S, p["cik"], day)) for p in state["picks"] if p["entry"] == str(entry.date())]
    done = {r["cik"] for r in S["reports"].values() if r["filed"] == day and r["state"] in ("scored", "none")}
    for p, at in new:
        if fill(at)[0] == entry:
            pick(S, p["sym"], p["cik"], at, p, now)
        elif p["cik"] not in done:
            miss(S, str(fill(at)[0].date()), p["sym"], "a pick of the live book that this scan did not see in time")
    S["evening"] = day


_kept: dict[pd.Timestamp, sb.Bars] = {}


def prices(day: pd.Timestamp, syms: list[str]) -> sb.Bars:
    """Daily bars up to the close of `day`, never a price of the session the orders are for. Only what is not here yet is asked."""
    if day not in _kept:
        _kept.clear()
        _kept[day] = {}
    have = _kept[day]
    if not (lost := [s for s in syms if s not in have]):
        return have
    got = {s: b.loc[:day] for s, b in fd.bars("IWM", lost, day - pd.Timedelta(days=480), day).items()}
    if "IWM" not in got or day not in got["IWM"].index:
        raise RuntimeError(f"Yahoo does not have the {day.date()} bars yet")
    have |= {s: b for s, b in got.items() if day in b.index}
    return got | have


def score(S: dict[str, Any], now: float, stop: float) -> None:
    """Score the waiting reports with the live book's own reader, the nearest auction first. What is not ready is tried again until its auction."""
    todo: dict[tuple[float, str], dict[str, dict[str, Any]]] = {}
    for accn, r in S["reports"].items():
        if r["state"] != "wait":
            continue
        session = pd.Timestamp(r["session"])
        ends = deadline(session, r["how"])
        if now >= ends:
            r["state"] = "missed" if r.get("why") != "no price" else "none"  # no price at all: a company without a listed share
            if r["state"] == "missed":
                miss(S, r["session"], r.get("sym", r["cik"]), r.get("why", "not read in time"))
        elif now >= max(r["next"], fd.closes(uf.sessions()[fd._at(session) - 1]) + 3600 * PLAIN.ready):
            todo.setdefault((ends, r["session"]), {})[accn] = r
    for (_, session), rows in sorted(todo.items()):
        a = fd._at(session) - 1
        day = uf.sessions()[a]
        need(int(session[:4]))
        past, state = fd.memory()
        win, known = fd.window(past, a), uf.listed(datetime.fromtimestamp(now, uf.NY).date())
        for r in rows.values():
            if r["cik"] in known:
                r["sym"] = known[r["cik"]][0]
            else:
                r["state"] = "none"
        price = prices(day, sorted({r["sym"] for r in rows.values() if r["state"] == "wait"}))
        for accn, r in rows.items():
            if r["state"] != "wait":
                continue
            if time.monotonic() > stop:
                return
            r["tries"] = r.get("tries", 0) + 1
            r["next"], b = now + RETRY * r["tries"], price.get(r["sym"])
            if b is None or b.empty or b.index[-1] < uf.sessions()[a - 5]:
                r["why"] = "no price"
                continue
            if day not in b.index:
                r["why"] = f"no price of {day.date()}"
                continue
            try:
                x = fd.look(r["cik"], accn, b, price["IWM"], a, r["filed"], win, state["spreads"])
            except Exception as e:  # one odd report must not hold up the others
                log.exception("filing drift, first auction: %s", r["sym"])
                r["why"] = f"{type(e).__name__}: {str(e)[:120]}"
                continue
            if x == "late":
                r["why"] = "its figures are not in the SEC's data"
            elif x is None:
                r["state"] = "none"
            else:
                r |= {"state": "scored", "score": round(x["score"], 4), "mc": round(x["mc"]), "half": round(x["half"], 5)}
                if x["score"] > fd.CUT and fd.SMALL <= x["mc"] < fd.BIG and x["half"] < fd.MAX_HALF:
                    why = f"report accepted {r['at'][:16]}: the accounts rank above {100 * x['score']:.1f}% of a year's filings; worth ${x['mc'] / 1e6:,.0f}m"
                    pick(S, r["sym"], r["cik"], pd.Timestamp(r["at"]), x | {"why": why}, max(now, time.time()) if now > time.time() - 86_400 else now)


def quotes(S: dict[str, Any], books: list[dict[str, Any]], now: float) -> None:
    """Bid and ask of what trades today: once in the first 15 minutes after the open, once in the last 10 before the close."""
    day = pd.Timestamp(datetime.fromtimestamp(now, uf.NY).date())
    if day not in uf.sessions():
        return
    opened, ends = deadline(day, "open") + 120, fd.closes(day)
    how = "open" if opened + 30 <= now < opened + 900 else "close" if ends - 600 <= now < ends else None
    if not how:
        return
    seen = S["quotes"].setdefault(str(day.date()), {"open": {}, "close": {}})[how]
    for s in sorted({o["sym"] for L in books if L["checked"] and uf.after(L["checked"]) == day for o in L["orders"] if o["at"] == how} - set(seen)):
        seen[s] = ud.quote(s) | {"read": datetime.now(UTC).isoformat(timespec="seconds")}


def tidy(S: dict[str, Any], now: float) -> None:
    old = str(pd.Timestamp(now - KEEP * 86_400, unit="s").date())
    S["reports"] = {k: r for k, r in S["reports"].items() if r["session"] >= old}
    S["quotes"] = {k: q for k, q in S["quotes"].items() if k >= old}
    S["picks"], S["missed"] = [p for p in S["picks"] if p["session"] >= old], S["missed"][-100:]
    S["gaps"] = S["gaps"][-20:]


# ── the accounts ──
def orders(S: dict[str, Any], L: dict[str, Any], session: pd.Timestamp) -> list[dict[str, Any]]:
    """What the account does in `session`: sell what it has held 21 sessions, a date fixed when it was bought, and buy the picks that were
    made before their auction. The best score first. A pick with `until` is not bought after that session (filing_drift_fresh.py)."""
    ends = {s: uf.after(p["day"], fd.HOLD) <= session or bool(L["killed"]) for s, p in L["positions"].items()}
    out = [{"sym": s, "at": "close", "sell": 1.0, "why": "stop rule" if L["killed"] else f"{fd.HOLD} sessions are over"} for s, e in ends.items() if e]
    if L["killed"]:
        return out
    new = [{"sym": p["sym"], "at": p["at"], "buy": 1 / fd.SLOTS, "slots": fd.SLOTS, "try": 0} | {k: p[k] for k in ("score", "half", "why", "accepted", "made", "until") if k in p}
           for p in S["picks"] if p["session"] == str(session.date()) and L["since"] <= p["made"] < deadline(session, p["at"])]
    buys = {o["sym"]: o for o in sorted(L["wait"] + new, key=lambda o: o["score"])
            if (o["sym"] not in L["positions"] or (o["at"] == "close" and ends[o["sym"]])) and o.get("until", "9") >= str(session.date())}
    return out + sorted(buys.values(), key=lambda o: -o["score"])


def behind(frames: sb.Bars, when: str) -> bool:
    """Is IWM behind SPY over the version's number of sessions, dividends included?"""
    n = re.fullmatch(r"trail(\d+)", when)
    if not n:
        raise RuntimeError(f"the hedge version {when} is not built")
    grown = pd.DataFrame({s: np.log((frames[s]["close"] + frames[s]["div"].fillna(0)) / frames[s]["prev"]) for s in ("IWM", "SPY")})
    last = grown.tail(int(n[1]))
    if len(last) < int(n[1]) or last.isna().any(axis=None):
        raise RuntimeError("bars of IWM or SPY are missing, so the hedge cannot be decided")
    return bool(last["IWM"].sum() < last["SPY"].sum())


def short(L: dict[str, Any], bar: pd.Series, day: str) -> None:
    """One session of the short in IWM, its gain or loss put into the cash: the night at the old size, a change at the open, the day at the new one."""
    h, o = L["short"], L["hedge"]
    worth = h["value"] * bar["open"] / bar["prev"]
    gain = h["value"] - worth - h["value"] * bar["div"] / bar["prev"]
    if o and o["for"] == day and o["made"] < deadline(pd.Timestamp(day), "open"):
        to = o["to"] * L["equity"]
        gain -= FEE * abs(to - worth)
        if to != worth:
            h |= {"entry": round(float(bar["open"]), 4), "day": day}
        worth = to
    end = worth * bar["close"] / bar["open"]
    gain += worth - end - worth * fd.IWM_LOAN / 252
    L["cash"] += gain
    L["short"] = h | {"value": float(end), "price": round(float(bar["close"]), 4), "pnl": round(h["pnl"] + float(gain), 2)}


def play(b: sb.Book, L: dict[str, Any], S: dict[str, Any], frames: sb.Bars, d: pd.Timestamp) -> None:
    """One session on real bars, by the live book's own code: a fill needs a bar with volume, and each pays the spread seen at its auction."""
    day = str(d.date())
    today = {s: f.loc[d] for s, f in frames.items() if d in f.index}
    L["orders"], before, closed = orders(S, L, d), copy.deepcopy(L["positions"]), len(L["trades"])
    asked = {o["sym"]: o for o in L["orders"]}
    seen = S["quotes"].get(day, {"open": {}, "close": {}})
    L["spreads"] = {"day": day, "seen": {s: seen[o["at"]].get(s) for s, o in asked.items()}}
    if b is not PLAIN:
        if "IWM" not in today:
            raise RuntimeError(f"no {day} bar for IWM")
        short(L, today["IWM"], day)
    bills = frames["^IRX"]["close"] / 100
    fd.play(b, L, today, float(bills[bills.index < d].iloc[-1]), day)
    for t in L["trades"][closed:]:
        t |= {k: before[t["sym"]][k] for k in ("at", "accepted", "quote", "half")}
    for s in set(L["positions"]) - set(before):
        L["positions"][s] |= {"at": asked[s]["at"], "accepted": asked[s]["accepted"], "quote": L["spreads"]["seen"][s]}
    L["wait"] = [o | {"at": "close"} for o in L["orders"] if "buy" in o]  # no trade today: the next close with one


def advance(b: sb.Book, L: dict[str, Any], S: dict[str, Any], now: float) -> None:
    """Play every new session, then decide the short for the next open."""
    due = sb.session_due(b, now)
    if L["since"] is None:
        need(due.year)
        L |= {"since": now, "last": str(due.date()), "checked": str(due.date()), "cash": b.equity0, "equity": b.equity0, "peak": b.equity0}
        return
    since, ends = pd.Timestamp(L["checked"]), deadline(uf.after(due), "open")
    names = {*L["positions"], *(o["sym"] for o in L["wait"]), *(p["sym"] for p in S["picks"] if L["checked"] < p["session"] <= str(due.date()))}
    frames = fd.bars("SPY", ["^IRX", "IWM", *sorted(names)], due - pd.Timedelta(days=300), due)
    if not {"SPY", "IWM", "^IRX"} <= set(frames):
        raise RuntimeError("no SPY, IWM or T-bill bars")
    frames = {s: f.loc[:due] for s, f in frames.items()}
    days = frames["SPY"].index
    week = uf.sessions()[max(fd._at(since) + 1, fd._at(due) - 4):]
    if len(gap := week[week <= due].difference(days)) and now < ends:
        raise RuntimeError(f"no {gap[0].date()} bar for SPY yet")
    for d in days[days > since]:
        lost = {s for s in names if s not in frames or d not in frames[s].index}
        partly = len(lost) > 0.2 * max(len(names), 5)
        if partly and now < ends:
            raise RuntimeError(f"no {d.date()} bars for {', '.join(sorted(lost)[:5])}")
        play(b, L, S, frames, d)
        for s, p in list(L["positions"].items()):
            if s not in lost:
                p |= {"idle": 0, "closes": [round(float(x), 4) for x in frames[s]["close"].loc[:d].tail(25)]}
            elif not partly:
                p["idle"] = p.get("idle", 0) + 1
                if p["idle"] >= fd.GONE and p.get("closes"):
                    fd.drop(L, s, str(d.date()))
    L["checked"] = str(due.date())
    if b is not PLAIN and due in days:
        entry = uf.after(due)
        rule, invested = need(entry.year), L["days"][-1]["invested"] if L["days"] else 0.0
        on = behind(frames, rule["when"])
        L["hedge"] = {"for": str(entry.date()), "to": round(rule["share"] * invested * on, 4), "made": max(now, time.time()) if now > time.time() - 86_400 else now,
                      "why": f"small companies are {'behind' if on else 'not behind'} the S&P over half a year; {invested:.0%} is in stocks"}


BLANK = sb.BLANK | {"spreads": {}, "wait": [], "hedge": None, "short": {"value": 0.0, "price": None, "entry": None, "day": None, "pnl": 0.0}}
PLAIN = sb.Book(rule="us-filing-drift-fast", file="us_filing_drift_fast.json", venue="us", decide=lambda session, ledger: [], tier="WIN", equity0=100_000.0,
                halt_pct=40,  # set at the start and kept: 1.25 x 32, the worst fall of the reviewer's five versions in round 21
                tested={"year_pct": 22.6, "sharpe": 1.64, "max_drawdown_pct": 35, "window": "2016 to 2026-12-21",
                        "note": "the reviewer's blend, five versions chosen each January, dead companies in; the simple form that trades here made 28.8%, "
                                "Sharpe 1.94, worst fall 24%, but it is one of the best of 54 versions, seen afterwards"},
                ready=1.5)
HEDGED = replace(PLAIN, rule="us-filing-drift-fast-hedged", file="us_filing_drift_fast_hedged.json",
                 halt_pct=25,  # not 1.25 x 8: that fall was lucky, the lab expects 10 to 20
                 tested={"year_pct": 24.4, "sharpe": 2.06, "max_drawdown_pct": 12, "window": "2016 to 2026-12-21", "trades": 828, "win_pct": 59,
                         "note": "the simple form that trades here, dead companies in, the short changed at the next open; the reviewer's blend, five versions "
                                 "chosen each January, made 21.8%, Sharpe 2.09, worst fall 9%"})
BOOKS = (PLAIN, HEDGED)


def finished(L: dict[str, Any]) -> bool:
    return sb.L_done(L) and not L["short"]["value"]


def tick(now: float | None = None) -> None:
    """One guarded look: quotes, new reports for up to 20 seconds, then both accounts."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = {b.file: copy.deepcopy(BLANK) | bot._read(b.file, {}) for b in BOOKS}
    if all(map(finished, old.values())) or bot.lid_closed():
        return
    S = load()
    before = copy.deepcopy(S)
    quotes(S, list(old.values()), t)
    if t >= S["until"]:
        stop = time.monotonic() + BITE
        try:
            read_feed(S, t)
            evening(S, t, stop)
            score(S, t, stop)
            S["until"], S["error"] = 0.0, None
        except Exception as e:  # shown by status and tried again
            log.exception("filing drift, first auction: the scan failed")
            S["until"], S["error"] = t + RETRY, f"{type(e).__name__}: {str(e)[:150]}"
    tidy(S, t)
    if before != S:
        save(S)
    for b in BOOKS:
        if not finished(old[b.file]):
            run(b, old[b.file], S, t)


def run(b: sb.Book, was: dict[str, Any], S: dict[str, Any], t: float) -> None:
    """One account: the sessions since its last look, then the orders for the next one."""
    L = copy.deepcopy(was)
    if t >= L["next_try"] and L["checked"] != str(sb.session_due(b, t).date()):
        try:
            advance(b, L, S, t)
            L["error"], L["next_try"] = None, 0.0
        except Exception as e:  # shown on the ledger and tried again; the account stays as it was
            log.exception("%s paper job failed", b.file)
            L = copy.deepcopy(was) | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": t + sb.RETRY}
    if L["checked"] and (plan := orders(S, L, uf.after(L["checked"]))) != L["orders"]:
        L["orders"], L["made"] = plan, t
    if L != was:
        with bot._lock() as got:
            if got and copy.deepcopy(BLANK) | bot._read(b.file, {}) == was:
                bot._write(b.file, L)


def status(books: tuple[sb.Book, ...] | None = None, S: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """For the API. Reads files only. `open_half_pct`: the half-spreads really seen at the open, against the tested estimate for the same fills."""
    S, out = S or load(), []
    for b in books or BOOKS:
        s, L = sb.status(b), copy.deepcopy(BLANK) | bot._read(b.file, {})
        rows = [{k: v for k, v in p.items() if k not in ("closes", "idle")} for p in s["positions"]]
        if h := L["short"]["value"]:
            rows.append({"symbol": "IWM", "side": "short", "qty": -round(h / L["short"]["price"], 2), "entry": L["short"]["entry"], "price": L["short"]["price"],
                         "day": L["short"]["day"], "weight": -round(h / L["equity"], 4), "stop": None})
        real = [(p["spread_in"]["half"], p["half"]) for p in [*L["positions"].values(), *L["trades"]] if p.get("at") == "open" and isinstance(p.get("spread_in"), dict)]
        out.append(s | {"positions": rows, "error": s["error"] or S["error"], "hedge": L["hedge"], "short_pnl": L["short"]["pnl"],
                        "missed": S["missed"][-10:], "gaps": S["gaps"][-5:], "opens_seen": len(real),
                        "open_half_pct": [round(100 * float(x), 2) for x in np.mean(real, axis=0)] if real else None})
    return out

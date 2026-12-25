"""Fix Clock on paper (round 23, lab wildcard): currencies around the 09:55 Tokyo fix and the 16:00 London fix, flat at the end of every day.

The rule is the lab's code as the reviewer rebuilt it, `scripts/research/round23/review_wildcard/rebuild.py` with `save_coded.py`: one set of pay days
(5, 10, 15, 20, 25 and month end, moved to the bank day before when Tokyo's banks are shut), not the three sets the lab's text describes.
- Pay day: long USDJPY in the morning until the fix, then short until 10:05 to 10:30 Tokyo.
- Tokyo banks shut on a weekday: short USDJPY in the morning.
- Last two weekdays of the month, London: m = the S&P 500's month up to the last close. Above zero, the dollar is shorted against EUR, GBP, AUD and JPY,
  a quarter each, until 15:59, and bought from 15:59 into the evening; below zero the other way round.
- Each January the best versions of each piece by past Sharpe, averaged; config/round23/fix_clock.json has them, made by
  `scripts/research/round23/wire_fix_clock.py`. A year without a choice or without its Tokyo holidays raises an error.
- Every version turns at 09:54, whatever minute it was chosen with: the price is flat to 09:55 and falls in the minute after, so late orders lose.

Judged after the fact, as Nasdaq Day Book is (`nq_day_book.py`): LSE Data stores a day once it ends, so a day is played from 00:30 UTC on the first bar
at or after each minute. LSE's bars are bid prices, as in the test. The spread is not assumed: it is Dukascopy's ask over its bid at that same minute.
A buy pays it, a sale does not; 0.3 basis points a side come on top. What was really quoted is this account's first question, so every trade
keeps its whole cost (`cost_bp`) and every day its spreads. A missing price raises an error and the day waits; after TRIES of them it is
passed over and says so.

Its own 100,000 dollar account in `fix_clock.json`, at most 1x. Interest on the idle cash is not counted, as in the test. Nothing reaches a broker.
"""

from __future__ import annotations

import copy
import json
import logging
import lzma
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from datetime import time as clock
from functools import lru_cache
from typing import Any
from zoneinfo import ZoneInfo

import httpx
import numpy as np
import pandas as pd

from lemma.data import lse
from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf
from lemma.forwardtest.lit_nq import first_try

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round23/fix_clock.json"
CACHE = bot.ROOT / "data/cache/fix_clock"  # one file a trade day; the next January's choice is made from them
TOKYO, LONDON = "Asia/Tokyo", "Europe/London"
CLOCKS = {TOKYO: ("08:00", "08:30", "09:00", "09:15", "09:30", "09:52", "09:53", "09:54", "09:55", "09:56", "09:57", "10:05", "10:10", "10:15",
                  "10:20", "10:30", "11:00", "12:00", "15:00"),
          LONDON: ("10:00", "12:00", "13:15", "14:00", "15:00", "15:59", "16:30", "17:00", "18:00")}  # every version's minutes
PAIRS = {"EURUSD": 1, "GBPUSD": 1, "AUDUSD": 1, "USDJPY": -1}  # the side that is short the dollar
TURN, FIX = "09:54", "15:59"
FEE = 0.3e-4      # commission 0.2 and slippage 0.1 basis points a side
LATE = 4          # minutes after the asked one in which the next bar still counts
APART = 0.003     # LSE and Dukascopy further from each other than this: one of them is wrong
RETRY = 600       # Dukascopy answers 503 for minutes at a time; the files it gave are kept
TRIES = 300       # two days of asking while the Mac is awake: a week with the lid shut costs no trade day
DUKA = "https://datafeed.dukascopy.com/datafeed/{pair}/{y}/{m:02d}/{d:02d}/{side}_candles_min_1.bi5"  # its January is 00
CANDLE = np.dtype([("t", ">i4"), ("open", ">i4"), ("close", ">i4"), ("low", ">i4"), ("high", ">i4"), ("volume", ">f4")])
Quotes = dict[str, dict[str, list[float] | None]]  # {pair: {minute: [bid, spread as a fraction]}}


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def of_year(key: str, year: int) -> Any:
    """There is no fallback: last year's choice or a guessed holiday is not the tested rule."""
    if not (got := config()[key].get(str(year))):
        raise RuntimeError(f"no {key} for {year} in {CONFIG.name}: see scripts/research/round23/wire_fix_clock.py")
    return got


# ── the calendar ──
def bank(day: date) -> bool:
    """Are Tokyo's banks open, so that a fix is made?"""
    return day.weekday() < 5 and day.isoformat() not in of_year("holidays", day.year)


def payday(day: date) -> bool:
    end = (pd.Timestamp(day) + pd.offsets.MonthEnd(0)).day
    for q in (5, 10, 15, 20, 25, end):
        t = day.replace(day=q)
        while t > day and not bank(t):
            t -= timedelta(days=1)
        if t == day and bank(day):
            return True
    return False


def pieces(day: date) -> list[str]:
    """What the rule trades on this day; the currency market is shut on Christmas Day and New Year's Day."""
    if day.weekday() > 4 or (day.month, day.day) in ((12, 25), (1, 1)):
        return []
    left = len(pd.bdate_range(day, pd.Timestamp(day) + pd.offsets.MonthEnd(0)))
    return (["up", "down"] if payday(day) else [] if bank(day) else ["shut"]) + (["before", "after"] if left <= 2 else [])


def step(day: date) -> date:
    return next(d for n in range(1, 5) if (d := day + timedelta(days=n)).weekday() < 5)


# ── the rule: rebuild.py, one day at a time ──
@dataclass(frozen=True)
class Leg:
    piece: str
    zone: str
    pair: str
    size: float             # of the account, below zero for a short of the pair
    ins: dict[str, float]   # {minute: share of the size}
    outs: dict[str, float]


SIZES = {"sign": lambda m: float(np.sign(m)), "prop": lambda m: float(np.clip(m / 0.04, -1, 1)), "big": lambda m: float(np.sign(m) * (abs(m) > 0.02))}


def shares(parts: list[tuple[str, float]]) -> dict[str, float]:
    out: dict[str, float] = defaultdict(float)
    for minute, x in parts:
        out[minute] += x
    return {k: v for k, v in sorted(out.items()) if v}


def legs(day: date, month: float, turn: str | None = TURN) -> list[Leg]:
    """The versions chosen for the year, added up to one position a piece. `turn` = None keeps each version's own minute, as the test did."""
    out: list[Leg] = []
    for piece in pieces(day):
        pick = of_year("picks", day.year)[piece]
        if not pick:
            continue  # no version of it had made money before that January
        n = 1 / len(pick)
        if piece in ("up", "down", "shut"):
            ins = shares([(turn if turn and piece == "down" else a, n) for a, _ in pick])
            outs = shares([(turn if turn and piece == "up" else b, n) for _, b in pick])
            out.append(Leg(piece, TOKYO, "USDJPY", 1.0 if piece == "up" else -1.0, ins, outs))
            continue
        sized = [(minute, SIZES[kind](month) * n) for kind, minute in pick]
        if total := sum(x for _, x in sized):
            free = shares([(minute, x / total) for minute, x in sized])
            for pair, side in PAIRS.items():
                ins, outs = (free, {FIX: 1.0}) if piece == "before" else ({FIX: 1.0}, free)
                out.append(Leg(piece, LONDON, pair, side * total / 4 * (1 if piece == "before" else -1), ins, outs))
    return out


def fill(leg: Leg, q: dict[str, list[float] | None]) -> tuple[float, float, float, float]:
    """Entry, exit, return on the account and cost of the round trip in basis points. A buy pays the spread of its minute, a sale gets the bid."""
    if lost := [t for t in (*leg.ins, *leg.outs) if not q.get(t)]:
        raise RuntimeError(f"no {leg.pair} price at {', '.join(lost)} {leg.zone}")
    at = lambda side, buys: sum(w * q[t][0] * (1 + q[t][1] * buys) for t, w in side.items())
    entry, out = at(leg.ins, leg.size > 0), at(leg.outs, leg.size < 0)
    spread = sum(w * q[t][1] for t, w in (leg.ins if leg.size > 0 else leg.outs).items())
    return entry, out, leg.size * (out / entry - 1) - abs(leg.size) * 2 * FEE, 1e4 * (spread + 2 * FEE)


def month_move(day: date) -> float:
    """The S&P 500 from the last close of the month before to the last New York close before this day."""
    close = sb.yahoo(["^GSPC"], pd.Timestamp(day.replace(day=1)))["^GSPC"]["close"]
    close = close[close.index < pd.Timestamp(day)]
    due = uf.sessions()
    if close.empty or close.index[-1] != due[due < pd.Timestamp(day)][-1]:
        raise RuntimeError(f"Yahoo has no S&P 500 close of the session before {day} yet")
    return float(close.iloc[-1] / close[close.index < pd.Timestamp(day.replace(day=1))].iloc[-1] - 1)


# ── the prices ──
def quoted(pair: str, day: date, side: str) -> pd.DataFrame:
    """Dukascopy's one-minute candles of a finished UTC day, open and volume. The file is kept until the trade day is complete."""
    path = CACHE / f"{pair}_{day}_{side}.bi5"
    if path.exists():
        raw = path.read_bytes()
    else:
        r = httpx.get(DUKA.format(pair=pair, y=day.year, m=day.month - 1, d=day.day, side=side), headers={"User-Agent": "paper-research-reader"}, timeout=8)
        if r.status_code != 200 or not r.content:
            raise RuntimeError(f"Dukascopy gave no {side} candles of {pair} for {day} (answer {r.status_code})")
        raw = r.content
    a = np.frombuffer(lzma.decompress(raw), CANDLE)
    if not ((a["low"] > 0) & (a["low"] <= a["open"]) & (a["open"] <= a["high"])).all():
        raise RuntimeError(f"Dukascopy's {side} candles of {pair} for {day} are not in the known form")
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    index = pd.Timestamp(day, tz="UTC") + pd.to_timedelta(a["t"].astype("int64"), unit="s")
    return pd.DataFrame({"open": a["open"] / (1e3 if pair.endswith("JPY") else 1e5), "volume": a["volume"].astype(float)}, index)


def first(s: pd.Series, t: pd.Timestamp) -> float | None:
    got = s[(s.index >= t) & (s.index <= t + pd.Timedelta(minutes=LATE))]
    return float(got.iloc[0]) if len(got) else None


def fetch(pair: str, zone: str, day: date) -> dict[str, list[float] | None]:
    """LSE's bar (a bid) and Dukascopy's spread at every version's minute."""
    at = {c: pd.Timestamp(datetime.combine(day, clock.fromisoformat(c), ZoneInfo(zone))).tz_convert("UTC") for c in CLOCKS[zone]}
    t = list(at.values())
    a, b = (x.strftime("%Y-%m-%dT%H:%M:%SZ") for x in (t[0], t[-1] + pd.Timedelta(minutes=LATE + 1)))
    rows = lse._cached(("fix_clock", pair, a), lse.TTL, lambda: lse.client().candles(
        f"{pair[:3]}_{pair[3:]}", "1m", start=a, end=b, limit=1000, market="forex"))
    if not rows:
        raise RuntimeError(f"LSE has no {pair} minutes for {day} yet")
    bars = pd.Series([float(r["open"]) for r in rows], pd.to_datetime([r["timestamp"] for r in rows], utc=True)).sort_index()
    bid, ask = (pd.concat([quoted(pair, d, side) for d in sorted({t[0].date(), t[-1].date()})]) for side in ("BID", "ASK"))
    live = (bid["volume"] > 0) & (ask["volume"] > 0)  # a minute without a quote repeats the last one
    out: dict[str, list[float] | None] = {}
    for c, x in at.items():
        p, lo, hi = first(bars, x), first(bid["open"][live], x), first(ask["open"][live], x)
        if p and lo and hi and not (abs(p / lo - 1) < APART and 0 <= hi / lo - 1 < APART):
            raise RuntimeError(f"{pair} at {c} on {day}: LSE says {p}, Dukascopy {lo} to {hi}")
        out[c] = [p, hi / lo - 1] if p and lo and hi else None
    return out


def quotes(day: date, zone: str) -> Quotes:
    path = CACHE / f"{day}_{zone.split('/')[1]}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    got = {pair: fetch(pair, zone, day) for pair in (["USDJPY"] if zone == TOKYO else PAIRS)}
    if all(v for q in got.values() for v in q.values()):
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(got), encoding="utf-8")
        tmp.replace(path)
    return got


# ── the account ──
def play(L: dict[str, Any], day: date) -> None:
    """One weekday, sized on the equity of the evening before. A quiet day costs no request."""
    todo, eq = pieces(day), L["equity"]
    if todo:
        of_year("picks", day.year)  # a missing choice is never passed over
    rows: list[dict[str, Any]] = []
    spreads: dict[str, float] = {}
    row: dict[str, Any] = {}
    try:
        for leg in legs(day, month_move(day) if "before" in todo else 0.0):
            q = quotes(day, leg.zone)[leg.pair]
            entry, out, ret, cost = fill(leg, q)
            city = leg.zone.split("/")[1]
            rows.append({"sym": leg.pair, "piece": leg.piece, "side": "long" if leg.size > 0 else "short", "opened": str(day), "closed": str(day),
                         "from": f"{min(leg.ins)} {city}", "to": f"{max(leg.outs)} {city}", "weight": round(abs(leg.size), 4),
                         "qty": round(abs(leg.size) * eq / (1 if leg.pair.startswith("USD") else entry)), "entry": round(entry, 6), "exit": round(out, 6),
                         "pnl": round(eq * ret, 2), "ret_pct": round(100 * ret, 5), "cost_bp": round(cost, 3), "why": leg.piece})
            spreads |= {f"{leg.pair} {t} {city}": round(1e4 * q[t][1], 3) for t in (*leg.ins, *leg.outs)}
    except Exception as e:
        if L["tries"] < TRIES:
            L["tries"] += 1  # only a missing price counts, never a missing choice or holiday list
            raise
        log.exception("fix clock: %s is passed over", day)
        rows, spreads, row = [], {}, {"passed_over": lse._safe(e)[:200]}
    L["trades"] += rows
    L["equity"] = eq * (1 + sum(r["ret_pct"] for r in rows) / 100)
    L["peak"], L["last"], L["checked"] = max(L["peak"], L["equity"]), str(day), str(day)
    if L["equity"] <= L["peak"] * (1 - BOOK.halt_pct / 100):
        L["killed"] = str(day)
    pnl: dict[str, float] = defaultdict(float)
    for r in rows:
        pnl[r["piece"]] += r["pnl"]
    L["days"].append({"day": str(day), "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / eq - 1), 5), "names": 0, "invested": 0.0,
                      "pieces": {k: round(v, 2) for k, v in pnl.items()}, "spread_bp": spreads} | row)
    L["orders"] = [] if L["killed"] else plan(day)
    for f in CACHE.glob("*.bi5"):
        f.unlink()


def plan(after: date) -> list[dict[str, Any]]:
    """The minutes of the next trade day, versions added up: what it buys or sells then, as a share of the account."""
    day = step(after)
    while not (todo := pieces(day)):
        day = step(day)
    moves: dict[str, float] = defaultdict(float)
    for leg in legs(day, 0.0):  # the month end is sized on the last New York close before it, so only its minutes are known here
        for side, way in ((leg.ins, 1), (leg.outs, -1)):
            for t, w in side.items():
                moves[t] += way * w * leg.size
    out = [{"sym": "USDJPY", "at": f"{day} {t} Tokyo", "side": "buy" if x > 0 else "sell", "weight": round(abs(x), 4),
            "why": "pay day" if "up" in todo else "Tokyo banks are shut"} for t, x in sorted(moves.items()) if abs(x) > 1e-9]
    if "before" in todo:
        pick = of_year("picks", day.year)
        for t in sorted({m for p in ("before", "after") for _, m in pick[p]} | {FIX}):
            out.append({"sym": ", ".join(PAIRS), "at": f"{day} {t} London", "side": "by the S&P 500's month", "weight": None, "why": "month end"})
    return out


# ── the clock ──
def start(now: float) -> str:
    """The last date whose Tokyo morning had begun: the first day played opens after the account does."""
    t = datetime.fromtimestamp(now, ZoneInfo(TOKYO))
    return (t.date() - timedelta(days=t.time() < clock(8))).isoformat()


BLANK: dict[str, Any] = sb.BLANK | {"tries": 0}
BOOK = sb.Book(rule="fx-fix-clock", file="fix_clock.json", venue="us", decide=lambda day, ledger: [], tier="MOONSHOT", equity0=100_000.0,
               halt_pct=15,  # 1.25 x 4.72 is under the round's floor of 15
               tested={"year_pct": 2.08, "sharpe": 1.23, "max_drawdown_pct": 4.72, "window": "2009 to 2026-12-11",
                       "note": "over cash; 1.95% a year turning at 09:54 as this account does, and -0.2% at double costs"})


def tick(now: float | None = None) -> None:
    """The books' loop calls this: one weekday a call. Runs while the crypto bot plays, as the US accounts do."""
    now = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = copy.deepcopy(BLANK) | bot._read(BOOK.file, {})
    if old["killed"] or now < old["next_try"]:
        return
    new = copy.deepcopy(old)
    try:
        if new["since"] is None:
            new |= {"since": now, "last": start(now), "equity": BOOK.equity0, "peak": BOOK.equity0, "orders": plan(date.fromisoformat(start(now)))}
        elif now < first_try(day := step(date.fromisoformat(old["last"]))) or bot.lid_closed():
            return
        else:
            play(new, day)
            new |= {"tries": 0, "made": now, "error": None, "next_try": 0.0}
    except Exception as e:  # shown on the ledger and tried again; the account stays as it was
        log.exception("fix clock paper job failed")
        new = old | {"error": f"{type(e).__name__}: {lse._safe(e)[:200]}", "next_try": now + RETRY, "tries": new["tries"]}
    with bot._lock() as got:
        if got and copy.deepcopy(BLANK) | bot._read(BOOK.file, {}) == old:
            bot._write(BOOK.file, new)


def status() -> dict[str, Any]:
    """For the API. Reads the file only: no network."""
    return sb.status(BOOK)

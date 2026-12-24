"""Nasdaq Day Book on paper (round 22, lab nq_day): Nasdaq and S&P 500 futures by day, long at night after late selling.

The rule is the reviewer's rebuild, `scripts/research/round22/review_nq_day/rebuild.py`, with his "one minute late" fills (`minute.py`).
Session = New York 09:30 to 16:00 in 78 five-minute bars. Noise = the mean of |close / 09:30 open - 1| over the last 14 full sessions, bar by bar.
- Band: every half hour long above max(open, yesterday's 16:00) x (1 + w x noise), short below min(open, yesterday) x (1 - w x noise), out on the
  wrong side of the session's volume-weighted price, last entry 15:30, flat at 16:00. The average of 24 versions: the first check 0 to 25 minutes
  after 10:00, w of 0.5, 0.75, 1 and 1.25.
- Day filter: z = yesterday's move / the noise at 16:00. Full size above -1, half above -1.5, none below.
- Fade: below -1.5, when today opens under yesterday's close, the opposite of the band.
- Opening range: a first bar whose body is a quarter of its range or more is followed at 09:36, stop at its other end, out at 16:00.
- Night: long from 16:01 to the next 09:30; the size is the share of the last 15, 30, 60 and 120 minutes that closed down. No night into or out
  of a half session.
- Weights: mean / variance of each piece over all earlier years, chosen each January; config/round22/nq_day_book.json has them, made by
  `scripts/research/round22/wire_nq_day_book.py`. A year without weights raises an error.
- Whole micro contracts on the equity of the evening before: MNQ $2 and MES $5 a point; one tick and $0.62 a contract a side.

Judged after the fact, as LIT NQ is (`lit_nq.py`): LSE Data stores a day once it ends, so a session is played from 00:30 UTC on real minutes, at the
prices of 16:01, 09:36 and one minute after each check. A day the app was shut is played later, so the record has no holes. A missing minute
raises an error and the session waits; four days later a session with 370 minutes or more counts as a trading halt, priced as the reviewer did.
LSE's series changes contract between Monday and Wednesday of expiry week. That jump is no profit: it is measured against the cash index, which
takes the closes up to Wednesday, so the sessions of those days are played together on Wednesday night.

Its own 100,000 dollar account in `nq_day_book.json`. Interest on the idle cash is not counted, as in the test. Nothing reaches a broker.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.data import lse
from lemma.data.market import _clean
from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf
from lemma.forwardtest.lit_nq import LSE_MARKET, NY, RETRY, WAIT_DAYS, first_try

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round22/nq_day_book.json"
CACHE = bot.ROOT / "data/cache/nq_day_book"  # one file a session; the next January's weights are made from them


@dataclass(frozen=True)
class Market:
    sym: str      # the micro contract traded
    lse: str      # the full-size contract's series: the same price
    cash: str     # its index on Yahoo
    dollars: float  # a point
    cost: float   # points a side


MARKETS = {"NQ": Market("MNQ", "NASDAQ100", "^NDX", 2.0, 0.56), "ES": Market("MES", "SP500", "^GSPC", 5.0, 0.374)}
STARTS, WIDTHS = range(6), (0.5, 0.75, 1.0, 1.25)
LOOK, FULL, MIN_BARS = 14, 390, 370
OPEN, LATE = 570, 1                       # 09:30 in minutes of the day; orders fill this many minutes after their signal
CLEAR = 0.0025                            # one step of the week must be over this: every change since September 2022 was 0.46% or more
NIGHT_LOOKS = (944, 929, 899, 839)        # the minutes that closed 15, 30, 60 and 120 minutes before 16:00
Bars = dict[str, pd.DataFrame]


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def weights(year: int) -> dict[str, float]:
    """The January choice for this year. There is no fallback: last year's weights are not the tested rule."""
    if not (got := config()["weights"].get(str(year))):
        raise RuntimeError(f"no weights chosen for {year}: run scripts/research/round22/wire_nq_day_book.py")
    return got


# ── the calendar ──
def kind(day: date) -> str:
    """full, half or closed, for the futures: on most New York holidays they still trade until 13:00."""
    if day.weekday() > 4 or day.isoformat() in config()["closed"]:
        return "closed"
    if pd.Timestamp(day) in uf.sessions():
        return "full" if sb.closing("us", day) == clock(16) else "half"
    return "closed" if day.month in (3, 4, 12) or (day.month, day.day) <= (1, 3) else "half"  # Good Friday, Christmas, New Year


def walk(day: date, step: int) -> Iterator[date]:
    """The open days before (-1) or after (+1) this one, half sessions included."""
    while True:
        day += timedelta(days=step)
        if kind(day) != "closed":
            yield day


def full(day: date, step: int) -> date:
    return next(d for d in walk(day, step) if kind(d) == "full")


# ── the minutes ──
def fetch(m: str, day: date) -> pd.DataFrame:
    """LSE's minutes from 09:30 to 16:04 New York, at most 395 rows."""
    a, b = (datetime.combine(day, t, NY).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") for t in (clock(9, 30), clock(16, 5)))
    rows = lse._cached(("nq_day", m, a), lse.TTL, lambda: lse.client().candles(
        MARKETS[m].lse, "1m", start=a, end=b, limit=1000, market=LSE_MARKET))
    if not rows:
        raise RuntimeError(f"LSE has no {m} minutes for {day} yet")
    df = pd.DataFrame(rows)
    return _clean(df.assign(time=df["timestamp"])[["time", "open", "high", "low", "close", "volume"]])


def minutes(b: pd.DataFrame) -> np.ndarray:
    ny = b.index.tz_convert(NY)
    return np.asarray(ny.hour * 60 + ny.minute)


def check(m: str, day: date, b: pd.DataFrame, now: float) -> None:
    """Every minute from 09:30 to 16:01 must be there: a hole is never read as "no trade"."""
    have = set(minutes(b).tolist())
    lost = [x for x in range(OPEN, OPEN + FULL + 2) if x not in have]
    if not (b[["open", "high", "low", "close"]] > 0).all().all():
        raise RuntimeError(f"LSE gave a {m} price of zero on {day}")
    key = {OPEN, OPEN + FULL - 1, OPEN + FULL + LATE}
    halted = now >= first_try(day) + WAIT_DAYS * 86_400 and FULL - len(lost) >= MIN_BARS and not key & set(lost)
    if lost and not halted:
        raise RuntimeError(f"{len(lost)} {m} minutes of {day} are missing at LSE, the first at {lost[0] // 60:02d}:{lost[0] % 60:02d} New York. "
                           f"If New York was closed that day, add it to `closed` in {CONFIG.name}")


def session_bars(day: date, now: float) -> Bars:
    """Both markets' minutes of a full session, kept on disk once they are complete."""
    path = CACHE / f"{day}.parquet"
    if path.exists():
        d = pd.read_parquet(path)
        return {m: d[d["market"] == m].drop(columns="market") for m in MARKETS}
    got = {m: fetch(m, day) for m in MARKETS}
    for m, b in got.items():
        check(m, day, b, now)
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    pd.concat([b.assign(market=m) for m, b in got.items()]).to_parquet(tmp)
    tmp.replace(path)
    return got


# ── the rule: rebuild.py, one session at a time ──
@dataclass
class Session:
    open: float
    close: np.ndarray   # 78 five-minute closes
    fill: np.ndarray    # 79 prices: what an order for bar j gets, and the 16:00 close
    vwap: np.ndarray
    orb: tuple[int, float, float]  # side, entry, exit
    share: float        # of the four late windows that closed down
    night: float        # the price of a night order


def session(b: pd.DataFrame, late: int = LATE) -> Session:
    """`late` = 0 fills in the minute of the signal, as the yearly weights were measured."""
    mi = minutes(b)
    day, t = b[(mi >= OPEN) & (mi < OPEN + FULL)], mi[(mi >= OPEN) & (mi < OPEN + FULL)]
    k = (t - OPEN) // 5
    g = day.groupby(k)
    a = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), v=("volume", "sum")).reindex(range(78))
    a["pv"] = ((day["high"] + day["low"] + day["close"]) / 3 * day["volume"]).groupby(k).sum()
    a["close"] = a["close"].ffill()  # a trading halt: the last price stands, nothing trades
    a[["v", "pv"]] = a[["v", "pv"]].fillna(0.0)
    on = (t - OPEN) % 5 == late
    fill = pd.Series(day["open"].to_numpy()[on], k[on]).reindex(range(78)).fillna(a["close"]).to_numpy()
    close, first = a["close"].to_numpy(), a.iloc[0]

    body, rng = first["close"] - first["open"], first["high"] - first["low"]
    side = int(np.sign(body)) if rng > 0 and abs(body) >= 0.25 * rng else 0
    entry, out = fill[1], close[-1]
    if side:
        stop = first["low"] if side > 0 else first["high"]
        rest = day[t >= OPEN + 5 + late]  # the stop is live from the minute of the entry
        hit = np.flatnonzero(rest["low"] <= stop if side > 0 else rest["high"] >= stop)
        if len(hit):
            out = side * min(side * stop, side * float(rest["open"].iloc[hit[0]]))
    ends = pd.Series(day["close"].to_numpy(), t).reindex([*NIGHT_LOOKS, OPEN + FULL - 1]).to_numpy()
    after = b["open"].to_numpy()[mi == OPEN + FULL + late]
    return Session(float(first["open"]), close, np.r_[fill, close[-1]], (a["pv"].cumsum() / a["v"].cumsum().clip(lower=1)).to_numpy(),
                   (side, float(entry), float(out)), float((ends[-1] < ends[:-1]).mean()), float(after[0]))


def band(s: Session, high: float, low: float, noise: np.ndarray) -> np.ndarray:
    """The average position of the 24 versions during each of the 78 bars, -1 to 1."""
    held = np.zeros(78)
    for start in STARTS:
        for w in WIDTHS:
            pos = 0
            for j in range(5 + start, 77, 6):  # the bars that close at a check: 10:00 + 5 x start, then every half hour
                c = s.close[j]
                if (pos > 0 and c < s.vwap[j]) or (pos < 0 and c > s.vwap[j]):
                    pos = 0
                if OPEN + 5 * (j + 1) <= 930:
                    if c > high * (1 + w * noise[j]):
                        pos = 1
                    elif c < low * (1 - w * noise[j]):
                        pos = -1
                held[j + 1:j + 7] = held[j + 1:j + 7] + pos / 24
    return held


def day_trades(s: Session, past: list[Session], jump: float, jump_before: float) -> dict[str, Any]:
    """The band and fade positions of a session. `past`: the 14 full sessions before it, oldest first; jumps are log contract changes."""
    noise = np.mean([np.abs(p.close / p.open - 1) for p in past], axis=0)
    prev = past[-1].close[-1] * math.exp(jump)
    z = (past[-1].close[-1] / (past[-2].close[-1] * math.exp(jump_before)) - 1) / noise[-1]
    pos = band(s, max(s.open, prev), min(s.open, prev), noise)
    return {"z": float(z), "band": pos * (1.0 if z > -1 else 0.5 if z > -1.5 else 0.0), "fade": -pos * float(z < -1.5 and s.open < prev)}


def points(pos: np.ndarray, fill: np.ndarray, cost: float) -> float:
    """What a path of positions earns in points, costs taken off; flat before the first bar and after the last."""
    return float((pos * np.diff(fill)).sum() - np.abs(np.diff(np.r_[0.0, pos, 0.0])).sum() * cost)


# ── the contract change ──
def expiry(day: date) -> date | None:
    """The third Friday of a quarter's last month, when `day` is the Monday, Tuesday or Wednesday before it."""
    friday = date(day.year, day.month, 1)
    friday += timedelta(days=(4 - friday.weekday()) % 7 + 14)
    return friday if day.month % 3 == 0 and 2 <= (friday - day).days <= 4 else None


def roll_days(friday: date) -> list[date]:
    return [d for d in (friday - timedelta(days=n) for n in (4, 3, 2)) if kind(d) == "full"]


def find_roll(friday: date, get: Callable[[date], dict[str, Session]], cash: dict[str, pd.Series]) -> dict[str, list[Any]]:
    """{market: [first session of the new contract, log jump]}: the biggest change of futures over cash index from Monday to Wednesday."""
    days = roll_days(friday)
    days = [full(days[0], -1), *days]
    out = {}
    for m, k in MARKETS.items():
        index = cash[k.cash].reindex([pd.Timestamp(d) for d in days]).to_numpy()
        if not (index > 0).all():
            raise RuntimeError(f"no {k.cash} close for every day of the expiry week of {friday} yet")
        step = np.diff(np.log([get(d)[m].close[-1] for d in days] / index))
        i = int(np.abs(step).argmax())
        if CLEAR and (np.abs(step) > CLEAR).sum() != 1:
            raise RuntimeError(f"no clear {m} contract change in the expiry week of {friday}: {np.round(step * 1e4, 1).tolist()} basis points")
        out[m] = [days[i + 1].isoformat(), float(step[i])]
    return out


def jumps(L: dict[str, Any], day: date, get: Callable[[date], dict[str, Session]]) -> dict[str, float]:
    if not (friday := expiry(day)):
        return dict.fromkeys(MARKETS, 0.0)
    if (key := friday.isoformat()) not in L["rolls"]:
        frames = sb.yahoo([k.cash for k in MARKETS.values()], pd.Timestamp(friday) - pd.Timedelta(days=7))
        L["rolls"][key] = find_roll(friday, get, {s: f["close"] for s, f in frames.items()} | {
            k.cash: pd.Series(dtype=float) for k in MARKETS.values() if k.cash not in frames})
    return {m: j if d == day.isoformat() else 0.0 for m, (d, j) in L["rolls"][key].items()}


# ── the account ──
def play(L: dict[str, Any], day: date, get: Callable[[date], dict[str, Session]], whole: Callable[[float], float] = np.round) -> None:
    """One full session: the night ends at 09:30, the day trades run, the next night starts at 16:01. All sized on last evening's equity."""
    past = [day]
    while len(past) <= LOOK:
        past.append(full(past[-1], -1))
    before, after = past[:0:-1], next(walk(day, 1))
    today, hist, w, eq = get(day), [get(d) for d in before], weights(day.year), L["equity"]
    jump, jump_before = jumps(L, day, get), jumps(L, before[-1], get)
    pnl: dict[str, float] = {}
    seen: dict[str, float] = {}

    def book(m: str, piece: str, side: float, qty: float, entry: float, out: float, dollars: float, opened: str) -> None:
        pnl[piece] = pnl.get(piece, 0.0) + dollars
        L["trades"].append({"sym": MARKETS[m].sym, "piece": piece, "side": "long" if side > 0 else "short", "opened": opened, "closed": str(day),
                            "qty": float(qty), "entry": round(entry, 2), "exit": round(out, 2), "pnl": round(dollars, 2),
                            "ret_pct": round(100 * dollars / eq, 4), "why": piece})  # % of the account: a future has no price paid

    for m, k in MARKETS.items():
        s, unit = today[m], eq / (today[m].open * k.dollars)
        if p := L["positions"].pop(k.sym, None):
            out = s.open / math.exp(jump[m])  # in the contract that was bought
            book(m, "night", 1, p["qty"], p["entry"], out, p["qty"] * k.dollars * (out - p["entry"] - 2 * k.cost), p["day"])
        t = day_trades(s, [h[m] for h in hist], jump[m], jump_before[m])
        seen[m] = round(t["z"], 3)
        pos = whole(unit * (w[f"band_{m}"] * t["band"] + w[f"fade_{m}"] * t["fade"]))
        if pos.any():
            i, name = int(np.flatnonzero(pos)[0]), "band" if t["band"].any() else "fade"
            book(m, name, pos[i], np.abs(pos).max(), s.fill[i], s.fill[-1], k.dollars * points(pos, s.fill, k.cost), str(day))
        side, entry, out = s.orb
        if side and (n := whole(unit * w[f"orb_{m}"])):
            book(m, "opening range", side, n, entry, out, n * k.dollars * (side * (out - entry) - 2 * k.cost), str(day))

    L["equity"] = eq + sum(pnl.values())
    L["peak"], L["last"], L["checked"], L["orders"] = max(L["peak"], L["equity"]), str(day), str(day), []
    if L["equity"] <= L["peak"] * (1 - BOOK.halt_pct / 100):
        L["killed"] = str(day)
    elif kind(after) == "full":
        for m, k in MARKETS.items():
            s = today[m]
            if n := whole(L["equity"] / (s.close[-1] * k.dollars) * weights(after.year)[f"night_{m}"] * s.share):
                L["positions"][k.sym] = {"side": "long", "qty": float(n), "entry": s.night, "price": s.night, "day": str(day),
                                         "weight": round(n * k.dollars * s.night / L["equity"], 4)}
                L["orders"].append({"sym": k.sym, "at": "open", "sell": 1.0, "why": f"the night ends at 09:30 New York on {after}"})
    L["days"].append({"day": str(day), "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / eq - 1), 4),
                      "names": len(L["positions"]), "invested": round(sum(p["weight"] for p in L["positions"].values()), 4),
                      "pieces": {a: round(b, 2) for a, b in pnl.items()}, "z": seen, "late_selling": {m: today[m].share for m in MARKETS}})


# ── the clock ──
def due(L: dict[str, Any], now: float) -> date | None:
    """The next full session, once LSE has stored it; in expiry week once it has stored that week's last roll day."""
    day = full(date.fromisoformat(L["last"]), 1)
    friday = expiry(day)
    return day if now >= first_try(roll_days(friday)[-1] if friday else day) else None


def start(now: float) -> str:
    """The last open day that had begun: the first session played opens after the account does."""
    day = datetime.fromtimestamp(now, NY)
    return next(walk(day.date() + timedelta(days=(day.time() >= clock(9, 30))), -1)).isoformat()


BLANK: dict[str, Any] = sb.BLANK | {"rolls": {}}
BOOK = sb.Book(rule="us-nasdaq-day-book", file="nq_day_book.json", venue="us", decide=lambda day, ledger: [], tier="WIN", equity0=100_000.0,
               halt_pct=15,  # 1.25 x 10.0 is under the round's floor of 15
               tested={"year_pct": 25.4, "sharpe": 2.18, "max_drawdown_pct": 10.0, "window": "2020 to 2026-12-22",
                       "note": "18.0% a year since 2023; with orders a minute late, as this account trades, 17.5%"})


def tick(now: float | None = None) -> None:
    """The books' loop calls this: one session a call. Runs while the crypto bot plays, as the other US accounts do."""
    now = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = copy.deepcopy(BLANK) | bot._read(BOOK.file, {})
    if old["killed"] or now < old["next_try"]:
        return
    new = copy.deepcopy(old)
    if new["since"] is None:
        new |= {"since": now, "last": start(now), "equity": BOOK.equity0, "peak": BOOK.equity0}
    elif (day := due(old, now)) is None or bot.lid_closed():
        return
    else:
        try:
            read = lru_cache(maxsize=None)(lambda d: {m: session(b) for m, b in session_bars(d, now).items()})
            play(new, day, read)
            new |= {"made": now, "error": None, "next_try": 0.0}
        except Exception as e:  # shown on the ledger and tried again; the account stays as it was
            log.exception("nasdaq day book paper job failed")
            new = old | {"error": f"{type(e).__name__}: {lse._safe(e)[:200]}", "next_try": now + RETRY}
    with bot._lock() as got:
        if got and copy.deepcopy(BLANK) | bot._read(BOOK.file, {}) == old:
            bot._write(BOOK.file, new)


def status() -> dict[str, Any]:
    """For the API. Reads the file only: no network."""
    return sb.status(BOOK)

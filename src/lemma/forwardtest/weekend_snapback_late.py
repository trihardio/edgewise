"""Weekend Snapback, late entry, on paper (round 22, lab wildcard): wait until the last day of a market break, then trade against its moves.

Binance's contracts on US shares trade on while New York is shut. The names that wander off come back when the shares trade again. The rule
is the reviewer's rebuild (`scripts/research/round22/review_wildcard/c2_late.py` with `beta21` of c6_gaps.py), copied and not changed:
- Break: two New York sessions more than a day apart. Coins: every USDT perp on a US share or fund, $1m or more a day over the 14 days
  before the break (an hour before a listing counts as zero).
- Reference: the price at 21:00 UTC on the last session. On the day before the next session read each name's move since then, less the
  median name's move. Over x: trade against it one hour later, at most 10% of the money a name and 100% in all.
- A name is left out when bitcoin explains over a fifth of its move: its beta to bitcoin (daily changes from 21:00 to 21:00, 60 days,
  against the move less the median) times bitcoin's own move. The reviewer: the choice of beta moves the result by 3 points.
- 200 settings: x of 0.5, 1, 1.5, 2 or 3%; read at 11:00, 15:00, 19:00 or 21:00 UTC; sold at 01:00, 02:00, 03:00, 04:00 or 06:00 UTC on the
  day of the session; the bitcoin filter on or off. The five with the best Sharpe over all earlier breaks trade, a fifth of the money each.
- Costs: 0.20% a side, or the fee plus half the real spread when that is more; real funding.

What each setting made on past breaks is in config/round22/weekend_snapback_late.json (`scripts/research/round22/wire_weekend_snapback.py`).
After each break the account works out the 200 results of that break from Binance's own bars and keeps them, so the next choice uses them.

The reviewer: 40 breaks, all in 2026, and the rule was found on those same weekends. It lives in small names. So it stays small: never more
than 100,000 dollars at work, $10,000 a name. Same bet as the other two Weekend Snapback accounts. An hour the Mac slept through is skipped.
Its own 100,000 USDT account in `weekend_snapback_late.json`; nothing reaches an exchange.
"""

from __future__ import annotations

import json
from functools import lru_cache
from itertools import pairwise, product
from statistics import median
from typing import Any

import numpy as np
import pandas as pd

from lemma.data import binance_budget
from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import us_filings as uf
from lemma.forwardtest import weekend_snapback as ws

CONFIG = bot.ROOT / "config/round22/weekend_snapback_late.json"
HOUR, BTC = ws.HOUR, "BTCUSDT"
SIZES, READS, OUTS = (0.005, 0.01, 0.015, 0.02, 0.03), (11, 15, 19, 21), (1, 2, 3, 4, 6)
GRID = list(product(SIZES, READS, OUTS, (True, False)))  # move, hour it is read, hour it is sold, bitcoin filter
BEST, PLACE, NAMES = 5, 0.10, 8
MIN_USD, OWN, COST = 1e6, 0.2, 0.002
VOLUME, BETA = 336, 1440   # hours before the break
READY = 9                  # hour of the last day of the break from which its names and the five settings are read
Opens = dict[str, dict[int, tuple[float, float]]]  # {perp: {hour: (open, dollars traded)}}
Base = dict[str, tuple[float, float]]              # {perp: (reference price, beta to bitcoin)}


# ── the clock ──
def hours(day: pd.Timestamp) -> int:
    """The hour, counted since 1970, at which a day begins in UTC."""
    return (day - pd.Timestamp(0)) // pd.Timedelta(hours=1)


def breaks(since: str, hour: int) -> list[tuple[str, int, int]]:
    """Every break whose next session is after `since` and that has begun by `hour`: (that session, reference hour, hour the session's day begins)."""
    days = uf.sessions()
    days = days[max(days.searchsorted(pd.Timestamp(since)), 0):]
    out = []
    for a, b in pairwise(days):
        if hours(a) + 21 > hour:
            return out
        if (b - a).days > 1:
            out.append((str(b.date()), hours(a) + 21, hours(b)))
    raise RuntimeError("the list of New York sessions has run out")


# ── the rule ──
def beta(name: list[float], coin: list[float]) -> float:
    """How far the name moves with bitcoin, over daily changes; 0 with twelve or fewer."""
    a, b = np.diff(np.log(name)), np.diff(np.log(coin))
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() <= 12:
        return 0.0
    a, b = a[ok], b[ok]
    return float(((a - a.mean()) * (b - b.mean())).mean() / b.var(ddof=1))


def signals(base: Base, price: dict[str, float], x: float, own: bool) -> dict[str, tuple[int, float]]:
    """{perp: (side, its move less the median name's)}. `price`: one hour's opens, bitcoin's too."""
    move = {s: price[s] / ref - 1 for s, (ref, _) in base.items() if s in price and s != BTC}
    if len(move) < NAMES:
        return {}
    middle, coin = median(move.values()), price[BTC] / base[BTC][0] - 1
    z = {s: m - middle for s, m in move.items() if abs(m - middle) > x}
    return {s: (-1 if d > 0 else 1, d) for s, d in z.items() if not (own and base[s][1] * coin / d > OWN)}


def results(base: Base, bars: Opens, paid: dict[str, list[tuple[int, float]]], day: int) -> list[float]:
    """What each of the 200 settings made on a finished break. `day`: the hour the next session's day begins. `paid`: (hour, funding rate)."""
    out = {}
    for x, read, own in product(SIZES, READS, (True, False)):
        t = day - 24 + read
        got = signals(base, {s: h[t][0] for s, h in bars.items() if t in h}, x, own)
        got = {s: side for s, (side, _) in got.items() if t + 1 in bars[s]}
        for end in OUTS:
            total = 0.0
            for s, side in got.items():
                grown = bars[s][max(h for h in bars[s] if h <= day + end)][0] / bars[s][t + 1][0]
                fund = sum(r for h, r in paid.get(s, []) if t + 1 < h <= day + end)
                total += side * (grown - 1) - side * fund - COST * (1 + grown)
            out[x, read, end, own] = total * min(PLACE, 1 / max(1, len(got)))
    return [out[k] for k in GRID]


def choose(table: dict[str, list[float]]) -> list[int]:
    """The five settings with the best Sharpe over the breaks in the table."""
    r = np.array([table[d] for d in sorted(table)])
    with np.errstate(all="ignore"):
        score = np.nan_to_num(r.mean(axis=0) / r.std(axis=0, ddof=1), nan=-9, posinf=-9, neginf=-9)
    return [int(i) for i in np.argsort(-score, kind="stable")[:BEST]]


@lru_cache(maxsize=1)
def past() -> dict[str, list[float]]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))["breaks"]


# ── public data ──
def read(names: list[str], start: int, n: int) -> Opens:
    def one(s: str) -> dict[int, tuple[float, float]]:
        with binance_budget.bulk():
            return {int(r[0]) // (HOUR * 1000): (float(r[1]), float(r[7])) for r in cn.klines(s, "1h", start * HOUR, n)}

    return cn.every(one, names, "hourly bars")


def prepare(ref: int) -> Base:
    """The names of a break with their price at its start and their beta."""
    names = [s["symbol"] for s in cn.get("exchangeInfo")["symbols"] if s.get("contractType") == "TRADIFI_PERPETUAL"
             and s.get("underlyingType") == "EQUITY" and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING"]
    if len(names) < 50:
        raise RuntimeError(f"Binance listed only {len(names)} perps on US shares")
    month = read(names, ref - VOLUME, VOLUME + 1)
    busy = [s for s, h in month.items() if ref in h and sum(q for t, (_, q) in h.items() if t < ref) / 14 > MIN_USD]
    if len(busy) < 20:
        raise RuntimeError(f"only {len(busy)} perps on US shares traded enough")
    days = range(ref - BETA, ref + 1, 24)
    at = {s: [h[t][0] if t in h else np.nan for t in days] for s, h in read([*busy, BTC], ref - BETA, BETA + 1).items()}
    if not np.isfinite(at[BTC]).all():
        raise RuntimeError("bitcoin's hourly bars have a hole")
    return {s: (p[-1], round(beta(p, at[BTC]), 6)) for s, p in at.items()}


def look_back(base: Base, ref: int, day: int) -> list[float]:
    """The 200 results of a break that is over, from Binance's bars and funding."""
    bars = read(list(base), ref, day + max(OUTS) - ref + 1)
    if sum(day + max(OUTS) in h for h in bars.values()) < 0.9 * len(bars) or BTC not in bars or any(day - 24 + h not in bars[BTC] for h in READS):
        raise RuntimeError("the bars of the last break are not complete")
    first = day - 24 + min(READS)
    stamps = fb.paid(list(base), first * HOUR, (day + max(OUTS)) * HOUR + 60)
    return [round(x, 8) for x in results(base, bars, {s: [(round(r["fundingTime"] / 3_600_000), float(r["fundingRate"])) for r in rows]
                                                      for s, rows in stamps.items()}, day)]


# ── the account ──
def opens(base: Base, hour: int) -> dict[str, float]:
    """The opening price of one hour for the names of a break and bitcoin."""
    price = {s: h[hour][0] for s, h in read(list(base), hour, 1).items() if hour in h}
    if BTC not in price or len(price) < 0.9 * len(base):
        raise RuntimeError(f"the last hour's bar arrived for {len(price)} of {len(base)} perps")
    return price


def enter(L: dict[str, Any], now: float, todo: list[int], price: dict[str, float], q: dict[str, dict[str, float]]) -> None:
    """The settings whose hour this is: judged on the open of the hour before, bought at the price of this moment."""
    B = L["break"]
    for i in todo:
        x, _, out, own = GRID[i]
        got = {s: v for s, v in signals(B["base"], price, x, own).items() if s in q}
        for s, (side, move) in got.items():
            ws.buy(L, now, s, side, B["money"] / BEST * min(PLACE, 1 / len(got)), q[s], [B["day"] + out], [i], move)


def look(L: dict[str, Any], now: float, b: ws.Book) -> None:
    """Sell what is due; keep the results of a break that is over; read the names of the one that runs; take its moves; mark."""
    hour, table = int(now // HOUR), past() | L["table"]
    todo: list[int] = []
    for date, ref, day in breaks(max(table), hour):
        if hour > day + max(OUTS):
            if L["lots"]:
                break  # the Mac slept: this look sells and saves, the next one goes on
            ran = L["break"]["date"] == date
            L["skipped"] += len(L["break"]["todo"]) if ran else BEST * bool(L["since"])
            L["table"][date] = look_back(L["break"]["base"] if ran else prepare(ref), ref, day)
            table = past() | L["table"]
        elif day - 24 + READY <= hour <= day - 24 + max(READS) + 1:
            if L["break"]["date"] != date:
                picks = choose(table)
                L["break"] = {"date": date, "day": day, "money": min(L["equity"], b.most), "versions": picks, "todo": picks, "base": prepare(ref)}
            todo = [i for i in L["break"]["todo"] if day - 24 + GRID[i][1] + 1 == hour]
            L["break"]["todo"] = [i for i in L["break"]["todo"] if i not in todo]
    price = opens(L["break"]["base"], hour - 1) if todo else {}
    q = ws.quotes() if todo or L["lots"] else {}
    ws.sell(L, ws.due(L, hour), q, now)
    enter(L, now, todo, price, q)
    ws.finish(L, now, q, b.halt)


BOOK = ws.Book(rule="crypto-weekend-snapback-late", file="weekend_snapback_late.json", look=look, most=100_000.0,
               halt=15.0,  # percent under the peak: 1.25 x the reviewer's worst fall of 2.8% is under the least we use
               blank=ws.BLANK | {"table": {}, "break": {"date": None, "versions": [], "todo": []}},
               tested={"sharpe": 3.45, "year_pct": 30.5, "max_drawdown_pct": 2.8,
                       "window": "2026-03-30 to 2026-12-21: +21.7% in nine months, stretched to a year"})


def tick(now: float | None = None) -> None:
    ws.tick(now, BOOK)


def status() -> dict[str, Any]:
    """The fields of weekend_snapback.status, and the settings of the break that runs or ran last. `skipped_hours`: settings whose hour was slept through."""
    L = bot._read(BOOK.file, BOOK.blank)
    said = [dict(zip(("move_pct", "read_utc", "sold_utc", "without_bitcoin"), (100 * GRID[i][0], *GRID[i][1:]), strict=True)) for i in L["break"]["versions"]]
    return ws.status(BOOK) | {"break": L["break"]["date"], "settings": said}

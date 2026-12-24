"""Weekend Snapback on paper: trade against the weekend moves of Binance's stock, ETF, metal and oil perps (round 20).

The rule is the reviewer's rebuild, `scripts/research/round20/review_statarb/w1_panel.py`, copied and not changed
(tests/test_weekend_snapback.py plays one of its weekends again on the same bars):
- Coins: every USDT perp Binance calls TRADIFI, with $0.5m or more traded a day over the four days before the weekend.
- Anchor: the open of Saturday 01:00 UTC. Every hour from Saturday 03:00 to Sunday 19:00 UTC the last closed hourly price is
  measured against it, as it is or minus the median perp's move. At x or more, under 40% raw, trade against it, the biggest
  move first; one trade a name a weekend, ten names a version.
- Out at Sunday 23:00, Monday 09:00 or Monday 14:00 UTC.
- The review found that picking last month's best version is a lottery (17% to 54% in six months), so this account trades the average of
  all 30: two ways to measure, x of 1.5, 2, 3, 4 and 6%, three exits. A version's place is 1% of the account, sold in thirds;
  a name that every version wants gets 10%, the $10,000 the review calls the most this market can take.
- Costs: 0.20% a side, the review's measured figure for $10,000 (0.05% fee, 0.15% to get through a thin book), or the fee plus half the
  real spread when that is more; real funding.

The bid, the ask and the money waiting at both are kept with every entry and every exit: no past record of weekend spreads exists.
An hour the Mac slept through is skipped, never filled afterwards: the next look judges the prices of its own hour. The
sales happen when the Mac is awake. Its own 100,000 USDT account in `weekend_snapback.json`, under the crypto bot's lock;
nothing reaches an exchange. weekend_snapback_exits.py (other hours to sell) and weekend_snapback_late.py (another entry) are accounts of
their own that run on the code below.
"""

from __future__ import annotations

import copy
import logging
import math
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from statistics import median
from typing import Any

from lemma.data import binance_budget
from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb

log = logging.getLogger(__name__)
RULE, FILE = "crypto-weekend-snapback", "weekend_snapback.json"
HOUR = 3_600
WAYS = [(relative, x) for relative in (False, True) for x in (0.015, 0.02, 0.03, 0.04, 0.06)]
EXITS = (47, 57, 62)                 # hours after Saturday 00:00 UTC: Sunday 23:00, Monday 09:00, Monday 14:00
ANCHOR, FIRST, LAST = 1, 3, 43       # Saturday 01:00; entries from Saturday 03:00 to Sunday 19:00
SLOTS, MIN_QV, CAP = 10, 5e5, 0.4
FEE, IMPACT = 5e-4, 1.5e-3
SETTLE = 20          # seconds past the hour: the bar that just closed is final and the funding of that moment is posted
RETRY = 120
HALT = 16.0          # percent under the peak: 1.25 x the reviewer's worst fall of 13.1%; frozen 2026-12-23
TESTED = {"sharpe": 1.95, "year_pct": 21.4, "max_drawdown_pct": 13.1,
          "window": "2026-07 to 2026-12: the total of 174 days, not a yearly rate"}
# Hours are counted since 1970. seen: last hour looked at. held: the names each of the ten entry versions traded this weekend
BLANK: dict[str, Any] = fb.BLANK | {"balance": fb.EQUITY0, "seen": None, "weekend": {"start": 0}, "lots": [], "trades": [],
                                    "skipped": 0, "funding": 0.0, "cost": 0.0}


@dataclass(frozen=True)
class Book:
    """One account that runs on this code. `look` is its hourly work."""
    rule: str
    file: str
    halt: float
    tested: dict[str, Any]
    look: Callable[[dict[str, Any], float, Book], None]
    exits: tuple[int, ...] = ()
    most: float = math.inf  # dollars the account trades with at most, however much it has made
    blank: dict[str, Any] = field(default_factory=lambda: BLANK)


def saturday(hour: int) -> int:
    """The hour the latest Saturday 00:00 UTC began (1 January 1970 was a Thursday)."""
    return ((hour // 24 - 2) // 7 * 7 + 2) * 24


# ── public data ──
def anchors(s0: int) -> dict[str, float]:
    """{perp: its Saturday 01:00 open} of the perps that traded enough in the 96 hours before Saturday."""
    names = [s["symbol"] for s in cn.get("exchangeInfo")["symbols"]
             if s.get("contractType") == "TRADIFI_PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING"]
    if len(names) < 50:
        raise RuntimeError(f"Binance listed only {len(names)} stock perps")

    def one(s: str) -> dict[int, tuple[float, float]]:
        with binance_budget.bulk():
            return {int(r[0]) // (HOUR * 1000) - s0: (float(r[1]), float(r[7])) for r in cn.klines(s, "1h", (s0 - 96) * HOUR, 99)}

    out = {}
    for s, rows in cn.every(one, names, "weekend anchors").items():
        qv = [q for h, (_, q) in rows.items() if h < 0]
        if ANCHOR in rows and len(qv) >= 90 and sum(qv) / 4 >= MIN_QV:
            out[s] = rows[ANCHOR][0]
    if len(out) < 20:
        raise RuntimeError(f"only {len(out)} stock perps traded enough")
    return out


def moves(anchor: dict[str, float], hour: int) -> dict[str, float]:
    """Each perp's move from its anchor to the close of the hour before `hour`."""
    got = cn.every(lambda s: cn.klines(s, "1h", (hour - 1) * HOUR, 1), list(anchor), "hourly closes")
    out = {s: float(r[0][4]) / anchor[s] - 1 for s, r in got.items() if r and int(r[0][0]) == (hour - 1) * HOUR * 1000}
    if len(out) < 0.9 * len(anchor):
        raise RuntimeError(f"the last hour's bar arrived for {len(out)} of {len(anchor)} perps")
    return out


def quotes() -> dict[str, dict[str, float]]:
    """{perp: best bid and ask, and the dollars waiting at each}."""
    out = {}
    for r in cn.get("ticker/bookTicker"):
        bid, ask = float(r["bidPrice"]), float(r["askPrice"])
        if 0 < bid <= ask:
            out[r["symbol"]] = {"bid": bid, "ask": ask, "bid_usd": round(bid * float(r["bidQty"])),
                                "ask_usd": round(ask * float(r["askQty"])), "spread_pct": round(200 * (ask - bid) / (ask + bid), 4)}
    return out


# ── the account ──
def mid(q: dict[str, float]) -> float:
    return (q["bid"] + q["ask"]) / 2


def side_cost(q: dict[str, float]) -> float:
    return FEE + max(IMPACT, q["spread_pct"] / 200)


def pay(L: dict[str, Any], p: dict[str, Any], dollars: float, cost: float) -> None:
    """Book a price gain (or funding) and a cost on a lot and on the account."""
    p["pnl"] += dollars - cost
    p["cost"] += cost
    L["balance"] += dollars - cost
    L["cost"] += cost
    L["coins"][p["sym"]] = L["coins"].get(p["sym"], 0.0) + dollars - cost


def sell(L: dict[str, Any], due: list[tuple[dict[str, Any], list[int]]], q: dict[str, dict[str, float]], now: float) -> None:
    """Close the thirds of each lot that are due, at the middle price of this moment, after the funding of the whole lot."""
    stamps = cn.funding({p["sym"] for p, _ in due}, min(p["paid"] for p, _ in due)) if due else {}
    for p, hours in due:
        f = sum(p["qty"] * (mark or p["entry"]) * rate for t, rate, mark in stamps[p["sym"]] if p["paid"] < t <= now)
        pay(L, p, -f, 0.0)
        p["funding"], p["paid"], L["funding"] = p["funding"] - f, now, L["funding"] - f
        quote = q.get(p["sym"])  # a perp that is gone closes at its last price
        price = mid(quote) if quote else p["price"]
        part = p["qty"] * len(hours) / len(p["left"])
        pay(L, p, part * (price - p["entry"]), abs(part) * price * (side_cost(quote) if quote else FEE + IMPACT))
        p["qty"] -= part
        p["left"] = [h for h in p["left"] if h not in hours]
        p["exits"].append({"t": now, "late_min": round(now / 60 - hours[0] * 60, 1), "parts": len(hours), "price": price, "quote": quote})
        if not p["left"]:
            L["lots"].remove(p)
            L["trades"].append({"symbol": f"BINANCE:{p['sym']}.P", "side": "long" if p["side"] > 0 else "short", "closed": now,
                                **{k: p[k] for k in ("opened", "versions", "move_pct", "entry", "quote", "exits")},
                                **{k: round(p[k], 4) for k in ("size", "funding", "cost", "pnl")},
                                "ret_pct": round(100 * p["pnl"] / p["size"], 4)})


def buy(L: dict[str, Any], now: float, s: str, side: int, size: float, quote: dict[str, float], left: list[int], versions: list[int], move: float) -> None:
    """Open a lot, long or short, at the middle price of this moment. `left`: the hours at which its equal parts are sold."""
    price = mid(quote)
    p = {"sym": s, "side": side, "opened": now, "versions": versions, "move_pct": round(100 * move, 3), "entry": price,
         "quote": quote, "size": size, "qty": side * size / price, "price": price, "paid": now, "pnl": 0.0, "cost": 0.0,
         "funding": 0.0, "left": left, "exits": []}
    L["lots"].append(p)
    pay(L, p, 0.0, size * side_cost(quote))


def enter(L: dict[str, Any], hour: int, now: float, move: dict[str, float], q: dict[str, dict[str, float]], exits: tuple[int, ...]) -> None:
    """Every version takes its biggest moves until its ten places are full. Versions that take the same side share a lot."""
    W, middle, wanted = L["weekend"], median(move.values()), {}
    for i, (relative, x) in enumerate(WAYS):
        own = {s: m - middle if relative else m for s, m in move.items()}
        for s in sorted((s for s in own if abs(own[s]) >= x and abs(move[s]) < CAP), key=lambda s: -abs(own[s])):
            if len(W["held"][i]) < SLOTS and s not in W["held"][i] and s in q:
                W["held"][i].append(s)
                wanted.setdefault((s, -1 if own[s] > 0 else 1), []).append(i)
    for (s, side), versions in wanted.items():
        buy(L, now, s, side, W["base"] * len(versions) / SLOTS / len(WAYS), q[s], [W["start"] + h for h in exits], versions, move[s])


def due(L: dict[str, Any], hour: int) -> list[tuple[dict[str, Any], list[int]]]:
    return [(p, hours) for p in L["lots"] if (hours := [h for h in p["left"] if h <= hour])]


def finish(L: dict[str, Any], now: float, q: dict[str, dict[str, float]], halt: float) -> None:
    """End of a look: mark the lots, check the stop rule, write the day's row."""
    for p in L["lots"]:
        p["price"] = mid(q[p["sym"]]) if p["sym"] in q else p["price"]
    L["equity"] = L["balance"] + sum(p["qty"] * (p["price"] - p["entry"]) for p in L["lots"])
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - halt / 100):
        L["killed"] = now
        sell(L, [(p, list(p["left"])) for p in L["lots"]], q, now)
        L["equity"] = L["balance"]
    held = cn.positions(L["lots"], L["equity"])
    L["positions"] = {s: p for s, p in held.items() if p["qty"] > 0}
    L["seen"], L["since"] = int(now // HOUR), L["since"] or now
    cr.record(L, now, -sum(p["qty"] * p["price"] for p in held.values() if p["qty"] < 0), sum(p["qty"] < 0 for p in held.values()))


def look(L: dict[str, Any], now: float, b: Book) -> None:
    """The hourly work: sell what is due, take the new moves inside the weekend window, mark, and check the stop rule."""
    hour = int(now // HOUR)
    s0 = saturday(hour)
    window = FIRST <= hour - s0 <= LAST
    if window and L["weekend"]["start"] != s0:
        L["weekend"] = {"start": s0, "base": min(L["equity"], b.most), "anchor": anchors(s0), "held": [[] for _ in WAYS]}
        L["skipped"] += hour - s0 - FIRST
    elif window:
        L["skipped"] += hour - L["seen"] - 1
    move = moves(L["weekend"]["anchor"], hour) if window else {}
    q = quotes() if window or L["lots"] else {}
    sell(L, due(L, hour), q, now)
    if window:
        enter(L, hour, now, move, q, b.exits)
    finish(L, now, q, b.halt)


BOOK = Book(RULE, FILE, HALT, TESTED, look, EXITS)


def tick(now: float | None = None, b: Book = BOOK) -> None:
    """The bot loop's one guarded call: one look an hour. Outside the weekend it only brings the day's row up to date, without network."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    if now % HOUR < SETTLE:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(b.blank) | bot._read(b.file, {})
        if L["killed"] or now < L["next_try"] or L["seen"] == int(now // HOUR) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            b.look(new, now, b)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("%s paper job failed", b.rule)
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
        bot._write(b.file, L)


def status(b: Book = BOOK) -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the closed trades and the spreads measured so far. No network."""
    L = copy.deepcopy(BLANK) | bot._read(b.file, {})
    into = [p["quote"]["spread_pct"] for p in [*L["trades"], *L["lots"]]]
    out = [e["quote"]["spread_pct"] for p in [*L["trades"], *L["lots"]] for e in p["exits"] if e["quote"]]
    return fb.status(b.file, b.rule, b.tested) | {
        "tier": "MOONSHOT", "venue": "crypto", "halt_pct": b.halt,
        "positions": [{"symbol": f"BINANCE:{s}.P", "side": "long" if p["qty"] > 0 else "short", **p}
                      for s, p in sorted(cn.positions(L["lots"], L["equity"]).items(), key=lambda kv: -abs(kv[1]["weight"]))],
        "spreads": {"entries": len(into), "entry_median_pct": median(into) if into else None,
                    "exits": len(out), "exit_median_pct": median(out) if out else None},
        "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]), "skipped_hours": L["skipped"]}

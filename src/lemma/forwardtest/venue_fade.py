"""New-Venue Listing Fade on paper: short a coin after its first day on Upbit, Bithumb or Coinbase (round 19, lab "events").

The rule is the reviewer's rebuild, `scripts/research/round19/review_events/venue.py`, copied and not changed
(tests/test_venue_fade.py plays its trades again on the same bars):
- Event: the first daily candle of a coin on Upbit KRW, Bithumb KRW or Coinbase USD/USDC. Short its Binance perp at the
  00:00 UTC after that day; Bithumb one day later, because its day starts at 15:00 UTC.
- Only perps at least 21 days old with $3m or more traded in the last 3 days. 10% of equity each, at most 10 at once, one a coin.
- Hedge: the same dollars long in the coins ranked 41-100 that month, in equal parts, bought and held (`cascade_rebound.ranks`).
- Out after `hold` days, or at a stop 30% above the entry, filled 1% worse.
- Costs: 0.15% a side on the coin, 0.10% on the hedge, real funding on both (the review charged the hedge a flat 0.03% a day).
`config/round19/venue_fade.json` holds the version of each year. 2026 and 2027 differ.

How a new coin is noticed: at 23:50 UTC the three public market lists (3 requests) are compared with the coins known so
far; only a new name costs a candle request, which dates its first day. `config/round19/venue_known.json` is the first list.
What is sold at midnight is decided and written down then. A day that was not looked at in time is looked at after midnight.
shortcut: a coin that starts trading on Upbit or Coinbase in the last ten minutes of a UTC day is found a day late and missed.
A name can belong to two coins, so the venue's price must agree with the perp's within 25% (KRW through the venue's own
USDT price). In doubt the coin is skipped, and `log` in the ledger says why.

The sale is at 00:00:05 UTC. The price falls 0.3% on average in the first five minutes (round 22, labs paper_gap and its review), and
the bot's loop is never there in time: it runs every account in turn, each under the one lock, and its first round after midnight takes
up to half an hour. So `watch`, a thread of its own, only reads the prices of all perps at 00:00:05, and the loop books the day's exits and
entries at those prices when it gets here. Nothing is backdated: a Mac that slept through midnight has no such prices and trades late,
at the price of that moment.

The stop would rest at the exchange, so it is played on 1-minute candles as in listing_short.py. The hedge of a stopped
short is sold when the Mac sees it. Entries are allowed up to 12 hours late (own test on the corrected coins, 2022-26:
2026 version 31.0% a year on time, 24.2% twelve hours late, 16.9% a day late); after that the coin counts as missed.
Its own 100,000 USDT account in `venue_fade.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import sys
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from types import ModuleType
from typing import Any

from lemma.data.crypto_universe import not_a_coin
from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import listing_short as ls
from lemma.screener.crypto import SAME_PRICE, Binance, _get, coin

log = logging.getLogger(__name__)
RULE, FILE, TIER = "crypto-venue-fade", "venue_fade.json", "MOONSHOT"
PICKS = json.loads((bot.ROOT / "config/round19/venue_fade.json").read_text(encoding="utf-8"))
SEED = json.loads((bot.ROOT / "config/round19/venue_known.json").read_text(encoding="utf-8"))
KRW = {"upbit": "https://api.upbit.com/v1", "bithumb": "https://api.bithumb.com/v1"}
COINBASE = "https://api.exchange.coinbase.com/products"
WAIT = {"upbit": 1, "bithumb": 2, "coinbase": 1}  # days from the first candle's UTC date to the entry
SIZE, SLOTS, MIN_AGE, MIN_QV = 0.10, 10, 21, 3e6
SIDE, HEDGE_SIDE, STOP_SLIP = 1.5e-3, 1e-3, 0.01
HALT = 32.0  # 1.25 x the 25.2% worst fall with December 2026 in; frozen 2026-12-22, before the first trade
LATE = 12.0          # hours after 00:00 UTC an entry may still be made
AFTER = 180          # seconds past 00:00 UTC: the 00:00 funding is posted and its candle has closed
EARLY = 600          # seconds before 00:00 UTC the coins of the next day are looked for
SALE, IN_TIME = 5, 55  # seconds past 00:00 UTC the prices of the day's trades are read, and when it is too late for that
BOOKED = 2 * 3_600   # a loop that comes later than this was paused: it trades at the prices of its own moment
DAY = 86_400
MISSED = "missed: the Mac or a feed was away on its entry day"
TESTED = {"sharpe": 0.65, "year_pct": 8.9, "max_drawdown_pct": 22.5, "window": "2022-01 to 2026-11"}
# daily, scanned: UTC day of the last daily work, and of the last look at each venue. events: coins waiting for their entry day
BLANK: dict[str, Any] = ls.BLANK | {"daily": 0, "scanned": {}, "next_scan": 0.0, "known": {v: SEED[v] for v in WAIT},
                                    "events": [], "log": [], "missed": 0}

# {UTC day: (when they were read, price by perp)}, or None while the thread waits. venue_fade_all.py uses the same prices
OPEN: dict[int, tuple[float, dict[str, float]] | None] = {}


def pick(now: float) -> dict[str, Any]:
    year = datetime.fromtimestamp(now, UTC).year
    return PICKS[str(max(int(y) for y in PICKS if y.isdigit() and int(y) <= year))]


# ── the venues ──
def listed(venue: str) -> dict[str, str]:
    """{coin: its market} of everything a venue lists. Coinbase keeps delisted pairs, the Korean lists do not."""
    if venue in KRW:
        out = {m["market"][4:]: m["market"] for m in _get(f"{KRW[venue]}/market/all") if m["market"].startswith("KRW-")}
    else:
        rows = [p for p in _get(COINBASE) if p["quote_currency"] in ("USD", "USDC")]
        out = {p["base_currency"]: p["id"] for p in sorted(rows, key=lambda p: p["quote_currency"], reverse=True)}
    if len(out) < 100:
        raise RuntimeError(f"{venue} listed only {len(out)} coins")
    return out


def candles(venue: str, market: str, count: int = 200) -> list[tuple[int, float]]:
    """(UTC day a daily candle starts in, close), oldest first. Empty before the first trade."""
    if venue in KRW:
        rows = _get(f"{KRW[venue]}/candles/days", market=market, count=count)
        if not isinstance(rows, list):  # Bithumb answers an error with status 200
            raise RuntimeError(f"{venue} {market}: {str(rows)[:80]}")
        got = [(datetime.fromisoformat(r["candle_date_time_utc"] + "+00:00").timestamp(), r["trade_price"]) for r in rows]
    else:
        got = [(r[0], r[4]) for r in _get(f"{COINBASE}/{market}/candles", granularity=DAY)]
    return sorted((int(t // DAY), float(c)) for t, c in got)


def dollars(venue: str, market: str) -> float:
    price = candles(venue, market)[-1][1]
    return price / candles(venue, "KRW-USDT", 1)[-1][1] if venue in KRW else price


def scan(L: dict[str, Any], venue: str, today: int) -> None:
    """Compare a venue's list with the known coins and date the new ones by their first candle."""
    known, new, events = set(L["known"][venue]), [], []
    for c, market in sorted(listed(venue).items()):
        if c in known or not (rows := candles(venue, market)):
            continue  # a coin listed but not trading yet is asked again tomorrow
        new.append(c)
        events.append({"venue": venue, "coin": c, "market": market, "day": rows[0][0] + WAIT[venue]})
    for e in events:
        if e["day"] >= int(L["since"] // DAY):
            L["events"].append(e)
        else:
            note(L, today, e, "its first candle is older than the account")
    L["known"][venue] = [*L["known"][venue], *new]
    L["scanned"][venue] = today


def note(L: dict[str, Any], today: int, e: dict[str, Any], what: str) -> None:
    L["log"] = [*L["log"], {"day": datetime.fromtimestamp(today * DAY, UTC).date().isoformat(), "venue": e["venue"],
                            "coin": e["coin"], "what": what}][-200:]
    log.info("venue fade: %s on %s: %s", e["coin"], e["venue"], what)


# ── the prices of 00:00:05 ──
def watch(day: int, clock: Callable[[], float] = time.time, wait: Callable[[float], None] = time.sleep) -> None:
    """Read the price of every perp just after UTC day `day` begins. It never touches a ledger, so it needs no lock."""
    while (left := day * DAY + SALE - clock()) > 0:
        wait(min(left, 5.0))  # short naps: one long one would not count the time the Mac sleeps
    while clock() < day * DAY + IN_TIME:
        try:
            px = fb.prices()
        except Exception as e:  # noqa: BLE001 - tried again until it is too late
            log.warning("venue fade: prices of 00:00:05 not read (%s)", e)
            wait(2.0)
            continue
        if (at := clock()) < day * DAY + 60:  # an answer that hung is not the price of midnight
            OPEN.clear()
            OPEN[day] = (at, px)
        return


def arm(day: int) -> None:
    if day not in OPEN:
        OPEN[day] = None
        threading.Thread(target=watch, args=(day,), name="venue-fade-open", daemon=True).start()


def opened(now: float) -> tuple[float, dict[str, float]] | None:
    return OPEN.get(int(now // DAY)) if now % DAY < BOOKED else None


# ── entries ──
def perps() -> dict[str, int]:
    """{Binance coin perp trading now: launch ms}."""
    info = {s["symbol"]: int(s["onboardDate"]) for s in _get(f"{Binance.base}/fapi/v1/exchangeInfo")["symbols"]
            if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING"
            and s.get("underlyingType", "COIN") == "COIN"}
    bases = {s[:-4] for s in info}
    out = {s: ms for s, ms in info.items() if not not_a_coin(s[:-4], bases)}
    if len(out) < 100:
        raise RuntimeError(f"Binance listed only {len(out)} coins")
    return out


def fits(e: dict[str, Any], live: dict[str, int], px: dict[str, float], today: int) -> tuple[str, float, float] | str:
    """(perp, dollars traded in 3 days, its rise over them) when the coin's perp may be shorted as day `today` begins, else why not."""
    same = [s for s in live if s in px and coin(s)[0] == e["coin"]]
    if not same:
        return "no Binance perp"
    usd = dollars(e["venue"], e["market"])
    agree = [s for s in same if 1 / SAME_PRICE < usd * coin(s)[1] / px[s] < SAME_PRICE]
    if len(agree) != 1:
        return f"price {usd:.6g} on {e['venue']} does not single out one of {', '.join(f'{s} at {px[s]}' for s in same)}"
    s = agree[0]
    if today * DAY * 1000 - live[s] < MIN_AGE * DAY * 1000:
        return f"{s} is under {MIN_AGE} days old"
    rows = {int(r[0]) // (DAY * 1000): r for r in fb._klines(s, 5)}
    if today - 1 not in rows:
        raise RuntimeError(f"{s}: the last day's candle is missing")
    three = [rows[today - d] for d in (3, 2, 1) if today - d in rows]
    traded = sum(float(r[7]) for r in three)
    if traded < MIN_QV:
        return f"{s} traded only ${traded / 1e6:.1f}m in 3 days"
    return s, traded, float(three[-1][4]) / float(three[0][1]) - 1


def plan(L: dict[str, Any], now: float, day: int, m: ModuleType) -> list[str]:
    """Write down which waiting coins are sold as UTC day `day` begins. Returns the coins that could not be read."""
    todo, failed = [e for e in L["events"] if e["day"] <= day and "sym" not in e], []
    if not todo:
        return []
    live, px = perps(), fb.prices()
    for e in todo:
        on_time = now <= e["day"] * DAY + LATE * 3_600
        try:
            got = (fits(e, live, px, e["day"]) if e["venue"] in m.pick(e["day"] * DAY)["venues"]
                   else "this year's version leaves this venue out")
        except Exception as x:  # noqa: BLE001 - tried again; when it is too late the coin counts as missed
            if on_time:
                log.warning("venue fade: %s not read (%s)", e["coin"], x)
                failed.append(e["coin"])
                L["scanned"][e["venue"]] = day - 1
                continue
            got = ("", 0.0, 0.0)
        if on_time and not isinstance(got, str):
            e |= dict(zip(("sym", "traded", "jump"), got, strict=True)) | {"planned": now}
            continue
        L["events"].remove(e)
        L["missed"] += not isinstance(got, str)
        note(L, day, e, got if isinstance(got, str) else MISSED)
    return failed


def lots(L: dict[str, Any], e: dict[str, Any], dollars: float, today: int) -> list[dict[str, Any]] | str:
    """The shorts to open for one planned coin (this version has one), or why none. dollars: a full place in the account."""
    if any(p["sym"] == e["sym"] for p in L["shorts"]):
        return f"{e['sym']} is already short"
    if len(L["shorts"]) >= SLOTS:
        return "ten shorts are open"
    rule = pick(today * DAY)
    return [{"size": dollars, "hedge": dollars, "d": rule["stop"], "until": today + rule["hold"]}]


def planned(L: dict[str, Any], at: float) -> list[dict[str, Any]]:
    """The coins that were decided on by the moment `at` and whose day has begun."""
    return [e for e in L["events"] if e["day"] <= at // DAY and e.get("planned", math.inf) <= at]


def sell(L: dict[str, Any], now: float, m: ModuleType) -> None:
    """The day's entries: at the prices of 00:00:05 for what was decided before, at the price of now for what was found later."""
    if seen := opened(now):
        enter(L, seen[1], seen[0], m)
    if planned(L, now):
        enter(L, fb.prices(), now, m)


def enter(L: dict[str, Any], px: dict[str, float], at: float, m: ModuleType) -> None:
    """Short what is planned at the prices `px` of the moment `at`, the most traded first, each with its own hedge."""
    today, due = int(at // DAY), sorted(planned(L, at), key=lambda e: -e["traded"])
    if not due:
        return
    L["events"] = [e for e in L["events"] if e not in due]
    if at > (L["last"] or 0):
        settle(L, px, at)  # funding up to now belongs to the hedge held until now
    else:
        fb.settle(L, px, {}, at)  # settled already: back to these prices, so that the hedge is traded at them
    dollars, names = SIZE * L["equity"], [n for n in cr.ranks(cr.month(int(at // 3_600)))[cr.TOP:cr.LAST] if n in px]
    if len(names) < 10:
        raise RuntimeError(f"hedge basket: only {len(names)} coins have a price")
    for e in due:
        s, late = e["sym"], at > e["day"] * DAY + LATE * 3_600
        L["missed"] += late
        opened = MISSED if late else m.lots(L, e, dollars, today) if s in px else f"{s} has no price any more"
        if isinstance(opened, str):
            note(L, today, e, opened)
            continue
        for x in opened:
            size, each = x["size"], x["hedge"] / len(names)
            p = {"venue": "binance", "sym": s, "coin": e["coin"], "listed_on": e["venue"], "meme": False, "side": SIDE,
                 "opened": at, "day": today, "late_h": round(at % DAY / 3600, 2),
                 "entry": px[s], "stop": px[s] * (1 + x["d"]), "left": 1.0,
                 "hit": False, "first": None, "part": 0.0, "last": 99.0,  # listing_short's targets; this rule has none
                 "real": -size * SIDE, "pnl": 0.0, "funding": 0.0, "cost": size * SIDE, "seen": math.ceil(at / 60),
                 "paid": int(at * 1000), "price": px[s], "fills": [],
                 **x, "hedge": {n: [each / px[n], px[n]] for n in names if each}}
            L["shorts"].append(p)
            L["cost"] += p["cost"]
            ls.mark(L, p, px[s])
        note(L, today, e, f"short {s} at {px[s]}")
    hedge(L, px)


# ── the account ──
def hedge(L: dict[str, Any], px: dict[str, float]) -> None:
    """Hold the sum of the open shorts' own baskets: only the difference is traded."""
    want: dict[str, float] = {}
    for p in L["shorts"]:
        for s, (qty, _) in p["hedge"].items():
            want[s] = want.get(s, 0.0) + qty
    for s in sorted(set(L["positions"]) | set(want)):
        old = L["positions"].pop(s, {"qty": 0.0, "price": 0.0})
        price = px.get(s, old["price"])
        cost = abs(want.get(s, 0.0) - old["qty"]) * price * HEDGE_SIDE
        L["equity"] -= cost
        L["cost"] += cost
        L["coins"][s] = L["coins"].get(s, 0.0) - cost
        if s in want:
            L["positions"][s] = {"qty": want[s], "price": price}
    for p in L["positions"].values():
        p["weight"] = round(p["qty"] * p["price"] / L["equity"], 5)


def settle(L: dict[str, Any], px: dict[str, float], now: float) -> None:
    """Mark the hedge and book its funding since the last time."""
    L["funding"] += fb.settle(L, px, fb.paid(list(L["positions"]), L["last"] or now, now), now)["funding"]
    L["last"] = now


def finish(L: dict[str, Any], gone: list[dict[str, Any]], px: dict[str, float]) -> None:
    """Complete the trade rows of shorts listing_short just closed (stops fill 1% worse here) and sell their hedges."""
    for p in gone:
        mine = f"BINANCE:{p['sym']}.P", p["opened"], round(100 * p["d"], 2), round(p["pnl"], 2)
        t = next(t for t in L["trades"] if "listed_on" not in t and (t["symbol"], t["opened"], t["stop_pct"], t["pnl"]) == mine)
        if t["fills"][-1]["why"] == "stop":
            worse = p["size"] * t["fills"][-1]["share"] * STOP_SLIP * p["price"] / p["entry"]
            L["equity"] -= worse
            L["cost"] += worse
            L["coins"][p["sym"]] -= worse
            t["pnl"], t["cost"] = round(t["pnl"] - worse, 2), round(t["cost"] + worse, 2)
            t["r"] = round(t["r"] - worse / p["size"] / p["d"], 3)
        t["listed_on"] = p["listed_on"]
        # before cost and funding; hedge_pnl holds what was sold with an earlier part
        t["hedge_pnl"] = round(p.get("hedge_pnl", 0.0) + sum(q * (px.get(s, e) - e) for s, (q, e) in p["hedge"].items()), 2)
    hedge(L, px)


def keeps(L: dict[str, Any], p: dict[str, Any], px: dict[str, float], at: float, today: int) -> bool:
    """Whether a part of a short whose time is up stays open. One version closes all of it."""
    return False


def positions(L: dict[str, Any], now: float, m: ModuleType) -> None:
    """Play the shorts' candles; once a UTC day close what is due, at the prices of 00:00:05 when there are some; then trade the hedge
    to match and check the stop rule."""
    today, held = int(now // DAY), list(L["shorts"])
    daily = L["daily"] < today
    seen = opened(now) if daily else None
    late = ls.look(L, math.ceil(seen[0] / 60) * 60 + ls.LAG if seen else now)  # up to the exits, with the funding of 00:00
    at, px = seen or (now, fb.prices() if held else {})
    if daily and held:
        live = perps()
        if stale := [s for s in late if s in live]:
            raise RuntimeError(f"candles not read: {', '.join(stale)}")
        for p in list(L["shorts"]):
            if p["sym"] in px:
                ls.mark(L, p, px[p["sym"]])
            if p["sym"] not in live or (today >= p["until"] and not m.keeps(L, p, px, at, today)):
                ls.close_now(L, p, {"binance": px}, at, "time" if p["sym"] in live else "delisted")
    gone = [p for p in held if p not in L["shorts"]]
    if daily or gone:
        settle(L, px, at)
        finish(L, gone, px)
    else:
        fb.settle(L, px, {}, now)
    L["peak"] = max(L["peak"], L["equity"])
    if not seen and L["equity"] <= L["peak"] * (1 - m.HALT / 100):  # never decided afterwards: the next look has the price of its own moment
        L["killed"], left = now, list(L["shorts"])
        settle(L, px, now)
        for p in left:
            ls.close_now(L, p, {"binance": px}, now, "stop rule")
        finish(L, left, px)
    L["since"], L["daily"] = L["since"] or now, today
    if late or now >= L["next_scan"]:  # a venue that was not read keeps its message until it is asked again
        L["error"] = f"candles not read: {', '.join(late)}" if late else None
    L["next_try"] = 0.0


def venues(L: dict[str, Any], now: float, m: ModuleType) -> None:
    """The daily look for new coins, at 23:50 UTC for the next day. One venue being down does not hold up the others."""
    day, down = int((now + EARLY) // DAY), []
    for v in WAIT:
        if L["scanned"].get(v, 0) < day:
            try:
                scan(L, v, day)
            except Exception as e:  # noqa: BLE001 - tried again with the next look
                log.warning("venue fade: %s not read (%s)", v, e)
                down.append(v)
    down += plan(L, now, day, m)
    L["next_scan"] = now + again(now) if down else 0.0
    if down:
        L["error"] = f"not read: {', '.join(down)}"


def again(now: float) -> int:
    """Seconds until a venue is asked again: before midnight every minute counts."""
    return 60 if now % DAY >= DAY - EARLY else fb.RETRY


def attempt(L: dict[str, Any], work: Callable[[dict[str, Any], float, ModuleType], None], now: float, retry: str,
            m: ModuleType) -> tuple[dict[str, Any], bool]:
    """Run `work` on a copy: a failed read leaves the ledger as it was, shows the error and is tried again later."""
    new = copy.deepcopy(L)
    try:
        work(new, now, m)
        cr.record(new, now, ls.value(new), len({p["sym"] for p in new["shorts"]}))
        return new, True
    except Exception as e:  # a failed read must not stop the bot loop
        log.exception("venue fade paper job failed")
        return L | {"error": f"{type(e).__name__}: {str(e)[:150]}", retry: now + (ls.LOOK if retry == "next_try" else again(now))}, False


def tick(now: float | None = None, m: ModuleType | None = None) -> None:
    """The bot loop's one guarded call: open shorts every 5 minutes, exits and entries once a UTC day, new coins at 23:50 UTC.
    `m` is the account's module, with its FILE, HALT, pick, lots and keeps: this one, or venue_fade_all."""
    m = m or sys.modules[__name__]
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    today, day = int(now // DAY), int((now + EARLY) // DAY)
    if day > today:
        arm(day)
    elif now % DAY < AFTER:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(m.FILE, {})
        look = L["scanned"] != dict.fromkeys(WAIT, day) and now >= L["next_scan"]
        due = look or L["daily"] < today or planned(L, now) or (L["shorts"] and now >= L["next_look"])
        if L["killed"] or now < L["next_try"] or not due or bot.lid_closed():
            return
        L, ok = attempt(L, positions, now, "next_try", m)
        if ok and look and not L["killed"]:
            L, _ = attempt(L, venues, now, "next_scan", m)
        if ok and planned(L, now) and not L["killed"]:
            L, _ = attempt(L, sell, now, "next_try", m)
        bot._write(m.FILE, L)


def status(m: ModuleType | None = None) -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the shorts, closed trades and what became of each new coin. No network."""
    m = m or sys.modules[__name__]
    L = copy.deepcopy(BLANK) | bot._read(m.FILE, {})
    shorts = [{"symbol": f"BINANCE:{p['sym']}.P", "side": "short", "qty": -p["size"] * p["left"] / p["entry"], "price": p["price"],
               "weight": round(-p["size"] * p["left"] * p["price"] / p["entry"] / L["equity"], 5), "entry": p["entry"], "stop": p["stop"],
               "opened": p["opened"], "until": p["until"] * DAY, "late_h": p["late_h"], "listed_on": p["listed_on"],
               "pnl": round(p["pnl"], 2)} for p in L["shorts"]]
    s = fb.status(m.FILE, m.RULE, m.TESTED)
    return s | {"tier": m.TIER, "venue": "crypto", "halt_pct": m.HALT, "positions": shorts + s["positions"],
                "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]), "missed": L["missed"], "waiting": L["events"],
                "log": L["log"][-30:][::-1]}

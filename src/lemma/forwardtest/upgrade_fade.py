"""Upgrade Fade on paper: short a coin from the hour of its network upgrade or hard fork, long BTC and ETH against it (round 20, lab wildcard).

The rule is the reviewer's rebuild, `scripts/research/round20/review_wildcard/` (fade.py, up_book.py, union.py), copied and not changed
(tests/test_upgrade_fade.py plays its trades again on the same bars):
- Events: the hour an upgrade is announced for, from Binance's and Bybit's notices, read by both the reviewer's and the lab's parser
  (event_notices.py). The coin has a USDT perp that traded over $1m a day in the last 7 days. One event a coin in 48 hours.
- At the first full hour at or after it: short the perp, long the hedge for the same dollars (BTC and ETH half each, or the 15 most traded
  alts, or none). Close both 96 or 168 hours later. No stop: a coin that is delisted closes at its last price.
- Skipped: a coin up 10% or more in 72 hours against the average coin.
- `config/round20/event_fades.json` holds the five settings of each year (filter, hours, hedge, size), a fifth of the account each: the best past
  Sharpe of 150 on the years before. A setting puts 25% of its part on an event, or 25% x 6% / the coin's daily volatility, 30% at most, and is
  never more than 100% short.
- Costs as tested: 0.05% plus 0.10% of slippage a side on the coin (1% on memecoins), 0.07% a side on the hedge, real funding on both.

One look an hour, at the price of that moment, just after the full hour. An entry may be up to 6 hours late (the lab: 11.1% a year against
18.0%), later than that it is counted in `missed`. So is an event whose hour we first read, or read changed, after it had passed: nothing is
filled backwards. The alt hedge is set back to equal parts at every look, as the review's hourly average does; here it also pays 0.07% on what
that trades, which the review left out. prize_fade.py runs the same account with its own events and picks. The reviewer expects 5 to 10% a year from here.
Its own 100,000 USDT account in `upgrade_fade.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from statistics import median
from typing import Any

import numpy as np

from lemma.data import binance_budget
from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import event_notices as en
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import listing_short as ls
from lemma.forwardtest import small_coin_carry as scc
from lemma.screener.crypto import Binance, Bybit

log = logging.getLogger(__name__)
PICKS = json.loads((bot.ROOT / "config/round20/event_fades.json").read_text(encoding="utf-8"))
HOUR, DAY = 3_600, 86_400
MIN_QV, GAP, LATE = 1e6, 48, 6       # dollars a day; hours between two events of a coin; hours an entry may be late
FEE, HEDGE = 5e-4, 7e-4
SETTLE = 20          # seconds past the hour: the new bar has its open and the funding of that moment is posted
RETRY = 300
NOT_ALTS = re.compile("^(?:BTC|ETH|USDC|BUSD|PAXG|XAU|XAG|BTCDOM|DEFI|FDUSD|TUSD)")  # the review's own pattern: it drops ETHFI too
# hour, entered: the last hour marked and the last one searched for events. slot: the last look at the notices. last_event: {group|perp: hour}.
# done: {event: its hour}. lots: one short with its hedge, for the settings that share its hours and hedge
BLANK: dict[str, Any] = fb.BLANK | {"hour": None, "entered": None, "slot": 0, "next_enter": 0.0, "next_learn": 0.0, "errors": {}, "alts": {"day": 0, "names": []},
                                    "lots": [], "trades": [], "events": [], "missed": [], "done": {}, "last_event": {}, "funding": 0.0, "cost": 0.0}


@dataclass(frozen=True)
class Fade:
    rule: str
    file: str
    what: str                                                    # "upgrade" or "prize": the events and the picks
    base: float                                                  # share of a setting's part on one event
    top: float                                                   # the most a quiet coin gets
    halt: float                                                  # percent under the peak; it then closes everything and stops for good
    takes: Callable[[list[Any], dict[str, Any]], bool]           # does this setting take this event?
    groups: Callable[[str], tuple[str, ...]]                     # the 48 hours are counted inside each of these


UPGRADE = Fade("crypto-upgrade-fade", "upgrade_fade.json", "upgrade", 0.25, 0.3, 25.0,  # 1.25 x the review's worst fall of 19.7%; frozen 2026-12-24
               lambda s, f: "all" in f["first"] and {"all": True, "run>0": f["run"] > 0, "run>3": f["run"] > 0.03, "run<10": f["run"] < 0.1,
                                                     "dv10": f["dv"] > 1e7}[s[0]], lambda kind: ("all",))
RULE, FILE, HALT = UPGRADE.rule, UPGRADE.file, UPGRADE.halt
TESTED = {"sharpe": 0.90, "year_pct": 18.7, "max_drawdown_pct": 19.7, "window": "2022-01 to 2026-12-21"}


def picks(F: Fade, now: float) -> list[list[Any]]:
    """The five settings of this year; the last three fields are hours held, hedge and size."""
    year, own = datetime.fromtimestamp(now, UTC).year, PICKS[F.what]
    return own[str(max(int(y) for y in own if int(y) <= year))]


# ── public data ──
def hours(ven: str, sym: str, first: int, n: int) -> dict[int, tuple[float, float]]:
    """{hour: (open, dollars traded)} of up to `n` hourly bars from hour `first` on. Hours are counted since 1970."""
    if ven == "binance":
        rows, q = cn.klines(sym, "1h", first * HOUR, n), 7
    else:
        rows, q = scc.bybit("kline", category="linear", symbol=sym, interval="60", start=first * HOUR * 1000, end=(first + n) * HOUR * 1000 - 1, limit=n), 6
    return {int(r[0]) // (HOUR * 1000): (float(r[1]), float(r[q])) for r in rows if float(r[1]) > 0}


def born(ven: str, sym: str) -> int:
    """The hour of the perp's first bar."""
    if ven == "binance":
        rows = hours(ven, sym, 1_567_296_000 // HOUR, 1)  # September 2019: Binance answers with the first bar after it
    else:
        info = scc.bybit("instruments-info", category="linear", symbol=sym)
        rows = hours(ven, sym, int(info[0]["launchTime"]) // (HOUR * 1000), 1000)
    if not rows:
        raise RuntimeError(f"{sym}: no first bar")
    return min(rows)


def average_coin(hour: int) -> float:
    """What the average coin did in the 72 hours before `hour`: the hourly mean over the Binance perps that traded over $1m the day before."""
    first = ((hour - 72) // 24 - 1) * 24

    def one(s: str) -> dict[int, tuple[float, float]]:
        with binance_budget.bulk():  # waits for room: other books read at the same minute
            return hours("binance", s, first, hour - first + 1)

    syms = fb.coins()
    got = fb._many(one, syms)
    if len(got) < fb.MIN_COINS * len(syms) or sum(hour in rows for rows in got.values()) < 0.9 * len(syms):
        raise RuntimeError(f"average coin: {sum(hour in r for r in got.values())} of {len(syms)} coins answered")
    moves: dict[int, list[float]] = {h: [] for h in range(hour - 72, hour)}
    for rows in got.values():
        traded = {d: sum(rows[h][1] for h in range(d * 24, d * 24 + 24) if h in rows) for d in range(first // 24, hour // 24)}
        for h, all_ in moves.items():
            if h in rows and h + 1 in rows and traded.get(h // 24 - 1, 0.0) > 1e6 and abs(r := rows[h + 1][0] / rows[h][0] - 1) < 0.8:
                all_.append(r)
    return sum(sum(m) / len(m) for m in moves.values() if len(m) > 5)


def facts(ven: str, sym: str, hour: int, memo: dict[int, float] | None) -> dict[str, float] | None:
    """What was known of the coin at the event's hour. `memo` keeps the average coin by hour; without it `run` is left out, which spares a read of
    every coin. None where it had no price 72 hours before: the review had no event there either."""
    rows = hours(ven, sym, hour - 336, 337)
    if hour not in rows:  # no answer, a late one, or a halted coin: asked again until the entry is too late
        raise RuntimeError(f"{sym}: no bar of the event's hour")
    if hour - 72 not in rows:
        return None
    run = {}
    if memo is not None:
        if hour not in memo:
            memo[hour] = average_coin(hour)
        run = {"run": rows[hour][0] / rows[hour - 72][0] - 1 - memo[hour]}
    o = np.array([rows[h][0] for h in sorted(rows) if h <= hour])
    return run | {"dv": sum(q for h, (_, q) in rows.items() if hour - 168 <= h < hour) / 7,
                  "vol": float(np.diff(np.log(o)).std() * 24**0.5), "age": (hour - born(ven, sym)) / 24}


def top_alts(day: int) -> list[str]:
    """The 15 most traded coins without BTC and ETH: median of the 14 days before UTC day `day`, a day without trade counts 0."""
    def one(s: str) -> float:
        with binance_budget.bulk():
            rows = cn.klines(s, "1d", (day - 14) * DAY, 14)
        q = {int(r[0]) // (DAY * 1000): float(r[7]) for r in rows}
        return median(q.get(d, 0.0) for d in range(day - 14, day))

    syms = [s for s in fb.coins() if not NOT_ALTS.match(s)]
    got = fb._many(one, syms)
    if len(got) < fb.MIN_COINS * len(syms):
        raise RuntimeError(f"alt hedge: only {len(got)} of {len(syms)} coins answered")
    return sorted(got, key=lambda s: -got[s])[:15]


def prices(L: dict[str, Any], more: bool = False) -> dict[str, dict[str, float]]:
    """{exchange: {perp: price}}, only of perps that trade now. Bybit is asked only when a lot (or `more`) needs it."""
    out = {"binance": fb.prices(), "bybit": {}}
    live = {"binance": set(Binance().perps()), "bybit": set()}
    if more or any(p["ven"] == "bybit" for p in L["lots"]):
        out["bybit"], live["bybit"] = {s: t["last"] for s, t in Bybit().tickers().items() if t["last"]}, set(Bybit().perps())
        if len(live["bybit"]) < 200:
            raise RuntimeError(f"Bybit listed only {len(live['bybit'])} perps")
    if len(live["binance"]) < 200:
        raise RuntimeError(f"Binance listed only {len(live['binance'])} perps")
    for ven, got in out.items():
        lost = live[ven] - got.keys()
        if len(lost) > 5 or any(p["ven"] == ven and p["sym"] in lost for p in L["lots"]):
            raise RuntimeError(f"{ven}: no price for {', '.join(sorted(lost)[:5])}")
    return {ven: {s: x for s, x in got.items() if s in live[ven]} for ven, got in out.items()}


# ── the account ──
def book(L: dict[str, Any], p: dict[str, Any], dollars: float) -> None:
    p["pnl"] += dollars
    L["equity"] += dollars
    L["coins"][p["sym"]] = L["coins"].get(p["sym"], 0.0) + dollars


def charge(L: dict[str, Any], p: dict[str, Any], cost: float) -> None:
    p["cost"] += cost
    L["cost"] += cost
    book(L, p, -cost)


def one_side(p: dict[str, Any]) -> float:
    """One side of the round trip, on the dollars the trade began with, as the review charged it."""
    return p["size"] * (FEE + p["slip"] + (HEDGE if p["legs"] else 0.0))


def mark(L: dict[str, Any], p: dict[str, Any], px: dict[str, dict[str, float]], stamps: dict[tuple[str, str], list[tuple[float, float, float | None]]],
         now: float) -> None:
    """Value both legs at the price of now and book the funding stamped since the last look. A short receives a positive rate."""
    since, move, paid = max(p["opened"], L["last"] or 0.0), 0.0, 0.0
    for ven, sym, leg in ((p["ven"], p["sym"], p), *(("binance", s, x) for s, x in p["legs"].items())):
        new = px[ven].get(sym, leg["price"])  # a coin that is gone keeps its last price
        move += leg["qty"] * (new - leg["price"])
        paid -= sum(leg["qty"] * (at or new) * rate for t, rate, at in stamps.get((ven, sym), []) if since < t <= now)
        leg["price"] = new
    p["funding"] += paid
    L["funding"] += paid
    book(L, p, move + paid)


def funding(L: dict[str, Any], now: float) -> dict[tuple[str, str], list[tuple[float, float, float | None]]]:
    held = sorted({s for p in L["lots"] for s in p["legs"]} | {p["sym"] for p in L["lots"] if p["ven"] == "binance"})
    out: dict[tuple[str, str], list[tuple[float, float, float | None]]] = {
        ("binance", s): [(round(r["fundingTime"] / 60_000) * 60, float(r["fundingRate"]), float(r.get("markPrice") or 0) or None) for r in rows]
        for s, rows in fb.paid(held, L["last"], now).items()}
    for s in sorted({p["sym"] for p in L["lots"] if p["ven"] == "bybit"}):
        out["bybit", s] = [(ms / 1000, rate, None) for ms, rate in ls.funding("bybit", s, int(L["last"] * 1000), int(now * 1000) + 1)]
    return out


def close(L: dict[str, Any], p: dict[str, Any], now: float, why: str) -> None:
    charge(L, p, one_side(p))
    L["lots"].remove(p)
    L["trades"].append({"symbol": f"{p['ven'].upper()}:{p['sym']}.P", "side": "short", "closed": now, "exit": p["price"], "why": why,
                        **{k: p[k] for k in ("opened", "entry", "event", "kind", "title", "hold", "hedge", "late_h", "settings")},
                        **{k: round(p[k], 4) for k in ("size", "funding", "cost", "pnl")}, "ret_pct": round(100 * p["pnl"] / p["size"], 4)})


def hedge(kind: str, size: float, px: dict[str, float], alts: list[str]) -> dict[str, dict[str, float]]:
    names_ = {"be": ["BTCUSDT", "ETHUSDT"], "alt": [s for s in alts if s in px], "no": []}[kind]
    if kind == "alt" and len(names_) < 10:
        raise RuntimeError(f"alt hedge: only {len(names_)} coins have a price")
    return {s: {"qty": size / len(names_) / px[s], "price": px[s]} for s in names_}


def alts(L: dict[str, Any], now: float) -> list[str]:
    if L["alts"]["day"] != int(now // DAY):
        L["alts"] = {"day": int(now // DAY), "names": top_alts(int(now // DAY))}
    return L["alts"]["names"]


def look(F: Fade, L: dict[str, Any], hour: int, now: float) -> None:
    """The hourly work on open trades: mark, close what is due, check the stop rule, set the alt hedges back to equal parts."""
    if L["lots"]:
        px, stamps = prices(L), funding(L, now)
        for p in list(L["lots"]):
            mark(L, p, px, stamps, now)
            if hour >= p["hour"] + p["hold"] or p["sym"] not in px[p["ven"]]:
                close(L, p, now, "time" if hour >= p["hour"] + p["hold"] else "delisted")
        L["peak"] = max(L["peak"], L["equity"])
        if L["equity"] <= L["peak"] * (1 - F.halt / 100):
            L["killed"] = now
            for p in list(L["lots"]):
                close(L, p, now, "stop rule")
        for p in [p for p in L["lots"] if p["hedge"] == "alt"]:
            new = hedge("alt", p["size"], px["binance"], alts(L, now))
            was = {s: x["qty"] * x["price"] for s, x in p["legs"].items()}
            charge(L, p, HEDGE * sum(abs(p["size"] / len(new) * (s in new) - was.get(s, 0.0)) for s in new.keys() | was.keys()))
            p["legs"] = new
    L["since"], L["last"], L["hour"] = L["since"] or now, now, hour


def enter(F: Fade, L: dict[str, Any], hour: int, now: float) -> None:
    """Open the events of this hour, and those of the last 6 hours that a sleeping Mac or a failed read held up."""
    S, new, failed, memo = en.load(), [], [], {} if F.what == "upgrade" else None  # no prize setting looks at the last 72 hours
    for e in en.events(S, F.what) if S["names"]["binance"] else ():
        key = "|".join(map(str, (e["coin"], e["kind"], e["hour"], e["key"])))
        if e["hour"] > hour or key in L["done"]:
            continue
        if e["known"] > e["hour"] * HOUR and e["t"] != e["rel"]:  # a prize that starts with its own notice cannot be known before it
            why = "its hour was read, or changed, after it had passed"
        elif hour - e["hour"] > LATE:
            why = f"over {LATE} hours late"
        else:
            new.append((key, e, en.find(e["coin"], S["names"])))
            continue
        L["done"][key] = e["hour"]
        if e["hour"] * HOUR > L["since"]:
            L["missed"].append({"coin": e["coin"], "kind": e["kind"], "event": e["t"], "why": why, "title": e["title"]})
    free = lambda e, sym: [g for g in F.groups(e["kind"]) if e["hour"] - L["last_event"].get(f"{g}|{sym}", -GAP) >= GAP]
    known: dict[Any, Any] = {}
    for _, e, found in new:
        k = found, e["hour"]
        if found and k not in known and free(e, found[1]):
            try:
                known[k] = facts(*found, e["hour"], memo)
            except Exception as x:  # noqa: BLE001 - one coin that does not answer must not hold up the others; it is tried again
                failed.append(f"{e['coin']}: {type(x).__name__} {str(x)[:80]}")
    ready = [(key, e, found) for key, e, found in new if not (found and free(e, found[1])) or (found, e["hour"]) in known]
    px: dict[str, dict[str, float]] = {}
    if any(known.values()):  # everything that can fail is read before the first event is booked
        px = prices(L, more=any(found[0] == "bybit" for found, _ in known))
        if any(s[-2] == "alt" for s in picks(F, now)):
            alts(L, now)
    for key, e, found in ready:
        f, first = known.get((found, e["hour"])), free(e, found[1]) if found else []
        row = {"coin": e["coin"], "kind": e["kind"], "event": e["t"], "title": e["title"], "by": e["by"]}
        if not found:
            row["result"] = "no perp"
        elif not first:
            row["result"] = "within 48 hours of its last event"
        elif not f:
            row["result"] = "no price 72 hours before"
        elif f["dv"] <= MIN_QV:
            row["result"] = "traded under $1m a day"
        else:
            L["last_event"] |= {f"{g}|{found[1]}": e["hour"] for g in first}
            row |= {"symbol": found[1], **{k: round(x, 5) for k, x in f.items()}, "result": trade(F, L, e, found, f | {"first": first}, px, hour, now)}
        L["done"][key] = e["hour"]
        L["events"].append(row)
    L["done"] = {k: h for k, h in L["done"].items() if h > hour - 120 * 24}
    L["last_event"] = {k: h for k, h in L["last_event"].items() if h > hour - 2 * GAP}
    L["events"], L["missed"] = L["events"][-200:], L["missed"][-100:]
    if failed:
        raise RuntimeError("; ".join(failed)[:140])
    L["entered"] = hour


def trade(F: Fade, L: dict[str, Any], e: dict[str, Any], found: tuple[str, str], f: dict[str, Any], px: dict[str, dict[str, float]], hour: int,
          now: float) -> str:
    """One lot for each pair of hours and hedge among the settings that take the event."""
    ven, sym = found
    if sym not in px[ven]:
        return "does not trade now"
    parts: dict[tuple[int, str], dict[str, float]] = {}
    five = picks(F, now)
    for s in five:
        if not F.takes(s, f):
            continue
        name = json.dumps(s)
        used = sum(p["settings"].get(name, 0.0) for p in L["lots"])
        want = F.base if s[-1] == "eq" else min(F.base * 0.06 / max(f["vol"], 0.005), F.top)
        w = min(want, 1 - used)  # never more than 100% short, first come first served
        if w > 0.001:
            parts.setdefault((s[-3], s[-2]), {})[name] = w
    for (hold, kind), settings in parts.items():
        size = L["equity"] * sum(settings.values()) / len(five)
        p = {"ven": ven, "sym": sym, "coin": e["coin"], "kind": e["kind"], "event": e["t"], "title": e["title"], "opened": now, "hour": hour,
             "late_h": round(now / HOUR - e["hour"], 2), "hold": hold, "hedge": kind, "settings": settings, "size": size, "qty": -size / px[ven][sym],
             "entry": px[ven][sym], "price": px[ven][sym], "slip": 0.01 if cn.meme(sym) else 2e-4 if sym in ("BTCUSDT", "ETHUSDT") else 1e-3,
             "legs": hedge(kind, size, px["binance"], alts(L, now) if kind == "alt" else []), "pnl": 0.0, "funding": 0.0, "cost": 0.0}
        L["lots"].append(p)
        charge(L, p, one_side(p))
    return f"short, {sum(sum(s.values()) for s in parts.values()) / len(five):.1%} of the account" if parts else "no setting takes it, or no room"


def learn(F: Fade, L: dict[str, Any], hour: int, now: float) -> None:
    """Bring the notices up to date (twice an hour, shared by both books). What is new is searched at the next tick."""
    if en.refresh(now)["slot"] >= en.slot(now):
        L["slot"], L["entered"] = en.slot(now), None


def tick(now: float | None = None, F: Fade = UPGRADE) -> None:
    """The bot loop's one guarded call. Exits come first and need no notice; then entries; then the notices for the hours ahead."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    hour = int((now - SETTLE) // HOUR)
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(F.file, {})
        steps = ((look, "next_try", lambda x: x["hour"] is None or x["hour"] < hour),
                 (enter, "next_enter", lambda x: x["hour"] == hour and x["entered"] != hour and not x["killed"]),
                 (learn, "next_learn", lambda x: x["slot"] < en.slot(now) and not x["killed"]))
        if L["killed"] or not any(now >= L[wait] and due(L) for _, wait, due in steps) or bot.lid_closed():
            return
        for step, wait, due in steps:
            if now < L[wait] or not due(L):
                continue
            new = copy.deepcopy(L)
            try:
                step(F, new, hour, now)
                new["errors"].pop(step.__name__, None)
                new[wait] = 0.0
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("%s: %s failed", F.rule, step.__name__)
                if step is not enter:  # what `enter` did for the coins that answered stands; the others are tried again
                    new = L
                new["errors"][step.__name__], new[wait] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
            L = new
            L["error"] = "; ".join(L["errors"].values()) or None
            L["positions"] = held(L)
            if step is not learn and L["last"]:
                cr.record(L, now, -sum(p["qty"] * p["price"] for p in L["lots"]), len({p["sym"] for p in L["lots"]}))
            bot._write(F.file, L)


def held(L: dict[str, Any]) -> dict[str, dict[str, float]]:
    """The hedge legs of all lots added up, in flow_book's shape."""
    out: dict[str, dict[str, float]] = {}
    for s, x in ((s, x) for p in L["lots"] for s, x in p["legs"].items()):
        q = out.setdefault(s, {"qty": 0.0, "price": x["price"], "weight": 0.0})
        q["qty"] += x["qty"]
        q["weight"] = round(q["qty"] * q["price"] / L["equity"], 5)
    return out


def status(F: Fade = UPGRADE, tested: dict[str, Any] = TESTED, tier: str = "WIN") -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the closed trades, the events seen and the ones ahead. Reads files only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(F.file, {})
    s, S, now = fb.status(F.file, F.rule, tested), en.load(), time.time()
    shorts = [{"symbol": f"{p['ven'].upper()}:{p['sym']}.P", "side": "short", "qty": p["qty"], "price": p["price"],
               "weight": round(p["qty"] * p["price"] / L["equity"], 5), "entry": p["entry"], "opened": p["opened"], "closes": (p["hour"] + p["hold"]) * HOUR,
               "event": p["event"], "title": p["title"], "hedge": p["hedge"], "late_h": p["late_h"], "pnl": round(p["pnl"], 2)} for p in L["lots"]]
    ahead = {(e["coin"], e["kind"], e["hour"]): e for e in en.events(S, F.what) if e["t"] > now} if S["names"]["binance"] else {}
    return s | {"tier": tier, "venue": "crypto", "halt_pct": F.halt, "positions": shorts + s["positions"], "trades": L["trades"][-50:][::-1],
                "closed": len(L["trades"]), "events": L["events"][-30:][::-1], "missed": L["missed"][-20:][::-1], "unread": en.unread(S),
                "next": [{"at": e["hour"] * HOUR, "coin": e["coin"], "kind": e["kind"], "from": e["ven"], "title": e["title"]} for e in ahead.values()][:20]}

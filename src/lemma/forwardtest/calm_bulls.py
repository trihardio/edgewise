"""Calm in Bulls on paper: long the calmest coins and short the wildest, only while bitcoin is above its 200-day average (round 21, lab calm_coins).

The rule is the reviewer's simulator, `scripts/research/round21/review_calm_coins/sim.py`, copied and not changed (tests/test_calm_bulls.py
gives his coins again; scripts/research/round21/wire_calm_bulls.py plays his account again day by day):
- Every UTC day, on closed daily bars: Binance coin perps by their 30-day median of dollars traded, at least $2m, 60 days old, top 100 or 200.
  Wildness is the deviation of daily log returns over 30, 90 or 180 days.
- Long the calmest 20% with half the money, short the wildest 20 or 40% with the other half, in equal parts. Held 28 days, not resized.
- A short closes when an hour's high reaches 1.5x its average entry, at the price after that hour.
- The gate is asked only on the day a part is renewed: closed, the part goes to cash. What is open stays until its own day.
- Five versions share the account, chosen every January (`config/round21/calm_bulls.json`). A year without a choice stops with an error.
- Costs: 0.05% a side plus 0.02% on majors, 0.10% on other coins, 1% on memecoins; real funding.

Not the lab's four parts a week apart but 28, one renewed every day: the reviewer ran all seven start days and his figures are their
average, so this account is that average and does not hang on one lucky start day.

Two differences from the test. A part whose version is dropped in January keeps its coins until its own day (the test changes over at
once), and each part lives on its own money (the test shares the five versions' daily returns out evenly).

A renewal the Mac slept through is made late, on the newest closed day (a day late made 11.6% a year against 11.3%). Stops are looked at
once an hour; one that was missed closes at the price found on waking. Its own 100,000 USDT account in `calm_bulls.json`, under the crypto
bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import time
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import miner_all as ma
from lemma.forwardtest import ml_crypto as ml

log = logging.getLogger(__name__)
RULE, FILE = "crypto-calm-bulls", "calm_bulls.json"
HALT = 15.0          # percent under the peak: 1.25 x the reviewer's worst fall of 12.0%; frozen 2026-12-24, before the first trade
TESTED = {"sharpe": 1.06, "year_pct": 12.3, "max_drawdown_pct": 12.0, "window": "2022-01 to 2026-12-22, versions chosen every January",
          "note": "Plan on about 5% a year: 4.8% without its ten best days, 6.1% without 2024, 5.4% at double costs. 2024 and 2025 made "
                  "nearly all of it. The bitcoin gate was found after seeing the same years; without a gate it made 1.8%."}

PICKS: dict[str, list[list[Any]]] = json.loads((bot.ROOT / "config/round21/calm_bulls.json").read_text(encoding="utf-8"))["picks"]
PARTS, LONG = 28, 0.2                # one part is renewed a day, each for 28 days
MIN_QV, MIN_AGE, MIN_NAMES = 2e6, 60, 10
SLIP_MEME = 1e-2
DAY, HOUR = 86_400, 3_600
RETRY = {"seen": 120, "day": 900}    # seconds after a failed look at the prices, and after a failed renewal
# seen: the hour of the last look. day: the last UTC day renewed. paid: funding is booked up to here. parts: {part: one account a version,
# {"cash", "stop", "lots": {coin: [quantity, average entry]}}}. positions and shorts: the coins added up, longs and shorts.
BLANK: dict[str, Any] = fb.BLANK | {"seen": None, "day": None, "paid": None, "parts": {}, "px": {}, "shorts": {}, "gate": None, "stops": [],
                                    "stopped": 0, "funding": 0.0, "cost": 0.0}


# ── the rule ──
def picks(year: int) -> list[list[Any]]:
    if str(year) not in PICKS:
        raise RuntimeError(f"no versions chosen for {year}: run scripts/research/round21/wire_calm_bulls.py")
    return PICKS[str(year)]


def universe(close: pd.DataFrame, qv: pd.DataFrame, top: int) -> pd.Index:
    """The most traded coins of the last closed day, most traded first."""
    med = qv.tail(30).median().where(qv.tail(30).notna().sum() >= 20)
    ok = close.iloc[-1].notna() & (med >= MIN_QV) & (close.notna().sum() >= MIN_AGE)
    return med[ok].sort_values(ascending=False, kind="stable").index[:top]


def choose(close: pd.DataFrame, qv: pd.DataFrame, days: int, top: int, short: float) -> tuple[list[str], list[str]]:
    """The calmest coins and the wildest, from daily closes up to the last closed day."""
    r = np.log(close / close.shift(1)).tail(days)
    wild = r.std().where(r.notna().sum() >= math.ceil(0.8 * days)).reindex(universe(close, qv, top)).dropna().sort_values(kind="stable")
    n = len(wild)
    if n < MIN_NAMES:
        return [], []
    return list(wild.index[:round(n * LONG)]), list(wild.index[n - round(n * short):])


def broad(close: pd.DataFrame, qv: pd.DataFrame, top: int) -> float:
    """Share of the universe above its 50-day average."""
    last = close.tail(50)
    ma50 = last.mean().where(last.notna().sum() >= 40).reindex(universe(close, qv, top)).dropna()
    return float((close.iloc[-1][ma50.index] > ma50).mean())


# ── public data ──
def bitcoin(today: pd.Timestamp) -> tuple[float, float]:
    """Bitcoin's last close and its 200-day average."""
    rows = [r for r in fb._klines("BTCUSDT", 201) if r[0] < today.timestamp() * 1000][-200:]
    if len(rows) < 200 or rows[-1][0] != (today - ma.DAY).timestamp() * 1000:
        raise RuntimeError("bitcoin's daily bars are not complete")
    close = [float(r[4]) for r in rows]
    return close[-1], sum(close) / 200


def bars(today: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Close and dollars traded by closed UTC day of the coins that trade now. The daily file is Miner All's: one download for both books."""
    coins = fb.coins()
    ma.CACHE.mkdir(parents=True, exist_ok=True)
    long = ml.kept(str(ma.CACHE / "days.parquet"), ma._days, coins, ma.DAYS, today, time.monotonic() + ma.SECONDS)
    long = long[long["sym"].isin(coins)]
    close, qv = (long.pivot(index="day", columns="sym", values=k).reindex(pd.date_range(end=today - ma.DAY, periods=ma.DAYS)).astype(float)
                 for k in ("close", "qv"))
    if (have := int(close.iloc[-1].notna().sum())) < fb.MIN_COINS * len(coins):
        raise RuntimeError(f"daily bars of {today - ma.DAY:%Y-%m-%d}: only {have} of {len(coins)} coins")
    return close, qv


# ── the account ──
def side_cost(sym: str) -> float:
    return 5e-4 + (SLIP_MEME if cn.meme(sym) else 2e-4 if sym in fb.MAJORS else 1e-3)


def accounts(L: dict[str, Any]) -> list[dict[str, Any]]:
    return [a for part in L["parts"].values() for a in part]


def held(L: dict[str, Any]) -> dict[str, float]:
    out: dict[str, float] = {}
    for a in accounts(L):
        for s, (q, _) in a["lots"].items():
            out[s] = out.get(s, 0.0) + q
    return out


def value(a: dict[str, Any], px: dict[str, float]) -> float:
    return a["cash"] + sum(q * px[s] for s, (q, _) in a["lots"].items())


def trade(L: dict[str, Any], a: dict[str, Any], sym: str, qty: float, price: float) -> None:
    """Bring one lot to `qty`. The average entry moves only when the lot grows or turns round."""
    old, avg = a["lots"].pop(sym, (0.0, 0.0))
    cost = abs(qty - old) * price * side_cost(sym)
    a["cash"] -= (qty - old) * price + cost
    L["cost"] += cost
    L["coins"][sym] = L["coins"].get(sym, 0.0) - cost
    if qty:
        if old * qty <= 0:
            avg = price
        elif abs(qty) > abs(old):
            avg = (old * avg + (qty - old) * price) / qty
        a["lots"][sym] = [qty, avg]


def mark(L: dict[str, Any], px: dict[str, float], stamps: dict[str, list[dict[str, Any]]], now: float) -> None:
    """The prices of this moment and the funding since the last look. A coin that is gone keeps its last price."""
    for s, q in held(L).items():
        old = L["px"][s]
        L["px"][s] = px.get(s, old)
        L["coins"][s] = L["coins"].get(s, 0.0) + q * (L["px"][s] - old)
    for a in accounts(L):
        for s, (q, _) in a["lots"].items():
            f = sum(q * float(r.get("markPrice") or L["px"][s]) * float(r["fundingRate"])
                    for r in stamps.get(s, []) if L["paid"] < r["fundingTime"] / 1000 <= now)
            a["cash"] -= f
            L["funding"] -= f
            L["coins"][s] -= f
    L["paid"] = now


def close_lots(L: dict[str, Any], highs: dict[str, float], gone: set[str], now: float) -> None:
    """Close the shorts whose stop was touched, and what no longer trades, at the marked price."""
    for a in accounts(L):
        for s, (q, avg) in list(a["lots"].items()):
            hit = q < 0 and a["stop"] and highs.get(s, 0.0) >= avg * (1 + a["stop"]) * (1 - 1e-6)
            if hit or s in gone:
                trade(L, a, s, 0.0, L["px"][s])
                if hit:
                    L["stopped"] += 1
                    L["stops"] = [*L["stops"], {"symbol": f"BINANCE:{s}.P", "t": now, "entry": avg, "stop": avg * (1 + a["stop"]),
                                                "price": L["px"][s]}][-50:]


def renew(L: dict[str, Any], part: int, orders: list[tuple[list[str], list[str], float]], px: dict[str, float]) -> None:
    """One part's 28 days are over: its accounts go to their new coins, or to cash. orders: a version's longs, shorts and stop."""
    new = L["parts"].setdefault(str(part), [{"cash": fb.EQUITY0 / PARTS / len(orders), "stop": 0.0, "lots": {}} for _ in orders])
    for a, (longs, shorts, stop) in zip(new, orders, strict=True):
        eq, a["stop"] = value(a, L["px"]), stop
        to = {s: eq / 2 / len(names) * side for names, side in ((longs, 1), (shorts, -1)) for s in names} if longs and shorts and eq > 0 else {}
        for s in sorted(set(a["lots"]) | set(to)):
            if s in to:
                L["px"][s] = px[s]
            trade(L, a, s, float(f"{to.get(s, 0.0) / L['px'][s]:.10g}"), L["px"][s])  # up to 10,000 lots: short numbers keep the file small


def book(L: dict[str, Any], now: float) -> None:
    """Bring the account's value, its peak, the coins added up and the day's row up to date."""
    q, idle = held(L), PARTS - len(L["parts"])
    L["px"] = {s: L["px"][s] for s in q}
    L["equity"] = fb.EQUITY0 * idle / PARTS + sum(value(a, L["px"]) for a in accounts(L))
    L["peak"] = max(L["peak"], L["equity"])
    rows = {s: {"qty": n, "price": L["px"][s], "weight": round(n * L["px"][s] / L["equity"], 5)} for s, n in q.items()}
    L["positions"], L["shorts"] = ({s: p for s, p in rows.items() if p["qty"] * side > 0} for side in (1, -1))
    cr.record(L, now, -sum(p["qty"] * p["price"] for p in L["shorts"].values()), len(L["shorts"]))


# ── the job ──
def look(L: dict[str, Any], now: float) -> None:
    """Every hour, for what is held: funding, the stops on the hours closed since the last look, and the stop rule of the account."""
    hour = int(now // HOUR)
    L["since"] = L["since"] or now
    if coins := held(L):
        px, stamps, trading = fb.prices(), fb.paid(list(coins), L["paid"], now), set(fb.coins())
        if len(trading) < fb.MIN_LISTED:  # a coin missing from this list is closed as dead
            raise RuntimeError(f"Binance listed only {len(trading)} coins")
        if lost := sorted(trading & set(coins) - set(px)):
            raise RuntimeError(f"no price for {', '.join(lost[:5])}")
        n = min(hour - L["seen"], 1_400)
        watch = sorted({s for a in accounts(L) if a["stop"] for s, (q, _) in a["lots"].items() if q < 0})
        rows = cn.every(lambda s: {int(r[0]) // (HOUR * 1000): float(r[2]) for r in cn.klines(s, "1h", (hour - n) * HOUR, n + 1)},
                        watch, "hourly bars") if n else {}
        if late := [s for s, r in rows.items() if s in trading and hour - 1 not in r]:
            raise RuntimeError(f"the last hour of {', '.join(late[:5])} is not there yet")
        mark(L, px, stamps, now)
        close_lots(L, {s: max((h for t, h in r.items() if t < hour), default=0.0) for s, r in rows.items()}, set(coins) - trading, now)
        book(L, now)
        if L["equity"] <= L["peak"] * (1 - HALT / 100):
            L["killed"] = now
            close_lots(L, {}, set(held(L)), now)
    L["seen"] = hour
    book(L, now)


def turn(L: dict[str, Any], now: float) -> None:
    """Once a UTC day: renew today's part, and those whose day was missed, on yesterday's closed bars."""
    day, today = int(now // DAY), pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    first = day if L["day"] is None else max(L["day"] + 1, day - PARTS + 1)
    versions, orders, data = picks(today.year), [], None
    btc, average = bitcoin(today)
    L["gate"] = {"day": f"{today:%Y-%m-%d}", "bitcoin": btc, "average": round(average, 2), "open": btc > average}
    for days, top, short, stop, gate in versions:
        go = {"always": True, "bull": btc > average, "bear": btc <= average}.get(gate)
        if go is not False and data is None:
            data = bars(today)
        if go is None:
            share = broad(*data, top)
            L["gate"]["broad"] = round(share, 3)
            go = share > 0.6 if gate == "broad" else share < 0.4
        orders.append((*(choose(*data, days, top, short) if go else ([], [])), stop))
    if names := {s for longs, shorts, _ in orders for s in (*longs, *shorts)}:
        px = fb.prices()
        if lost := sorted(names - set(px)):
            raise RuntimeError(f"no price for {', '.join(lost[:5])}")
    else:
        px = {}
    mark(L, px, {}, now)  # look has just booked the funding; from here on it is counted for the new coins
    for d in range(first, day + 1):
        renew(L, d % PARTS, orders, px)
    L["day"], L["last"] = day, now
    book(L, now)


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: one look an hour, from two minutes past. Between them it returns without network."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    if now % HOUR < fb.AFTER:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        due = {"seen": int(now // HOUR), "day": int(now // DAY)}
        if L["killed"] or now < L["next_try"] or all(L[k] == x for k, x in due.items()) or bot.lid_closed():
            return
        for step, key in ((look, "seen"), (turn, "day")):  # a renewal that fails must not hold up a stop
            if L[key] == due[key] or L["killed"]:
                continue
            new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
            try:
                step(new, now)
                new["error"], new["next_try"], L = None, 0.0, new
                bot._write(FILE, L)
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("calm in bulls paper job failed")
                L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY[key]
                bot._write(FILE, L)
                break


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the gate and the last stops. No network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    both = sorted((L["positions"] | L["shorts"]).items(), key=lambda kv: -abs(kv[1]["weight"]))
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT, "gate": L["gate"], "stops": L["stops"][::-1], "stopped": L["stopped"],
        "positions": [{"symbol": f"BINANCE:{s}.P", "side": "long" if p["qty"] > 0 else "short", **p} for s, p in both]}

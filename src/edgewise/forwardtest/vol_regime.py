"""Volatility regime options book on paper: buy BTC and ETH options when they are cheap, sell capped ones when dear (round 19).

The rule is the reviewer's rebuild, `scripts/research/round19/review_options/` (book.py, run.py), copied and not changed
(tests/test_vol_regime.py picks its strikes and results again):
- p = the place of today's DVOL (Deribit's volatility index at 08:00 UTC) in its last 365 and last 180 days, averaged.
  Buying weight clip(2 x (0.75 - p)), selling weight clip(2 x (p - 0.25)), both between 0 and 1.
- Every Friday at 12:00 UTC, for each coin: buy 7 structures in equal parts (0.50-delta straddles of 7 to 42 days, 0.25-delta
  strangles of 14 and 28 days) and sell 6 (put spreads, iron condors, an iron butterfly: 0.30 or 0.50 sold, 0.10 bought).
  Notional of one = half the equity x weight x 7 / days / structures in the leg. Held to expiry, no delta hedge.
- `config/round19/vol_regime.json` holds the structures each January keeps.

Prices are Deribit's live quotes: bought at the ask, sold at the bid, on listed strikes. A structure with a leg that has no
two-sided quote, or an absurd one, is skipped and logged. The mark price only values what is held; it is never a fill.
The Mac may be asleep at 12:00: entries are allowed until 20:00 UTC (the review's real prints ran to then), later is a missed week.

Money: the options are coin-settled, one contract is one coin, and prices are in coin. The account is in dollars: each coin
amount is turned into dollars at the index of that moment, so a payoff of max(S - K, 0) / S coins is max(S - K, 0) dollars.
A bought structure needs its premium in cash, a sold one the most it can pay out; without that cash it is skipped.
Its own 100,000 USD account in `vol_regime.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import time
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pandas as pd

from edgewise.forwardtest import bot, options
from edgewise.forwardtest import flow_book as fb

log = logging.getLogger(__name__)
RULE, FILE = "crypto-vol-regime-options", "vol_regime.json"
PICKS = json.loads((bot.ROOT / "config/round19/vol_regime.json").read_text(encoding="utf-8"))
COINS = options.COINS
LOT = {"BTC": 0.1, "ETH": 1.0}  # Deribit's smallest order in coins
# (call, |delta|, +1 bought or -1 sold), in the review's order: the first 0.50 leg names the strike of both
LEGS = {"straddle": [(True, 0.5, 1), (False, 0.5, 1)], "strangle": [(True, 0.25, 1), (False, 0.25, 1)],
        "put spread": [(False, 0.3, -1), (False, 0.1, 1)],
        "iron condor": [(False, 0.3, -1), (False, 0.1, 1), (True, 0.3, -1), (True, 0.1, 1)],
        "iron butterfly": [(False, 0.5, -1), (False, 0.1, 1), (True, 0.5, -1), (True, 0.1, 1)]}
EXPO = 0.5                       # of equity, a coin
MARK, OPEN, LATEST = 8 * 3600 + 300, 12 * 3600, 20 * 3600  # seconds into the UTC day: daily mark, first and last entry
WIDE = 0.0020                    # half-spread of the index that is absurd: 4 x the 5 bp of a normal near-the-money quote
STALE = 600                      # seconds a quote sheet may be old
HALT = 25.0                      # percent under the peak: 1.25 x the reviewer's worst fall of 20.3%; it then stops for good
TESTED = {"sharpe": 0.94, "year_pct": 17.0, "max_drawdown_pct": 20.3, "window": "2021-01 to 2026-12"}
# positions stays empty (flow_book.status reads it); `book` holds the open structures, `weeks` one line a Friday
BLANK: dict[str, Any] = fb.BLANK | {"book": [], "trades": [], "weeks": [], "cost": 0.0}


# ── the rule ──
def pick(day: date) -> dict[str, Any]:
    return PICKS[str(max(int(y) for y in PICKS if y.isdigit() and int(y) <= day.year))]


def place(closes: dict[date, float], today: date) -> float:
    """p: where today's DVOL sits in its last 365 and 180 days (ties count half), averaged. 0 lowest, 1 highest."""
    if today not in closes:
        raise RuntimeError("today's 08:00 UTC DVOL is not out yet")
    s = pd.Series(closes)
    s = s.set_axis(pd.to_datetime(s.index)).asfreq("D").ffill(limit=5)
    out = []
    for n in (365, 180):
        v = s.iloc[-n:].dropna()
        if len(v) < 90:
            raise RuntimeError(f"only {len(v)} days of DVOL")
        out.append(float(v.rank(pct=True).iloc[-1]))
    return sum(out) / 2


def expiry(listed: set[float], friday: date, days: int) -> float | None:
    """The Friday 08:00 UTC expiry for this length: exact for 7 and 14 days, else the nearest within 7 days, the shorter on a tie."""
    away = {}
    for e in listed:
        d = datetime.fromtimestamp(e, UTC)
        if d.weekday() == 4 and (gap := (d.date() - friday).days) > 0:
            away[gap] = e
    ok = [g for g in away if abs(g - days) <= (0 if days in (7, 14) else 7)]
    return away[min(ok, key=lambda g: (abs(g - days), g))] if ok else None


def legs(kind: str, rows: list[dict[str, Any]], now: float) -> list[dict[str, Any]]:
    """The listed options nearest the target deltas, among `rows` of one expiry."""
    out, atm = [], None
    for call, target, sign in LEGS[kind]:
        side = sorted((r for r in rows if r["call"] == call), key=lambda r: r["strike"])
        if not side:
            raise options.Skip("no option listed")
        years = (side[0]["expiry"] - now) / (365 * options.DAY)
        if target == 0.5 and atm:
            leg = next((r for r in side if r["strike"] == atm), None)
            if leg is None:
                raise options.Skip(f"no {'call' if call else 'put'} at {atm:g}")
        else:
            off = [abs(abs(options.delta(r["forward"], r["strike"], r["iv"], years, call)) - target) for r in side]
            leg = side[off.index(min(off))]
            atm = leg["strike"] if target == 0.5 else atm
        out.append(leg | {"sign": sign})
    if len({x["name"] for x in out}) < len(out):
        raise options.Skip("two legs on one strike")
    return out


def check_quotes(xs: list[dict[str, Any]]) -> None:
    for x in xs:
        if not (x["bid"] and x["ask"] and x["mark"]) or x["ask"] < x["bid"]:
            raise options.Skip(f"no quote on {x['name']}")
        half = (x["ask"] - x["bid"]) / 2
        if half > WIDE or half > x["mark"] / 2:  # the review never charged more than half the price
            raise options.Skip(f"spread too wide on {x['name']}: {x['bid']:g} / {x['ask']:g}")


def fee(price: float) -> float:
    return min(options.FEE, options.CAP * price)


def width(xs: list[dict[str, Any]]) -> float:
    """The most a sold spread can pay out, in dollars a coin: its wider side."""
    side = {c: [x["strike"] for x in xs if x["call"] == c] for c in (False, True)}
    return max(max(k) - min(k) for k in side.values() if k)


# ── Deribit ──
def chain(coin: str, now: float) -> tuple[float, list[dict[str, Any]]]:
    """(index price, every listed option of the coin with its live quote). One call."""
    raw = options._api("get_book_summary_by_currency", currency=coin, kind="option")
    if not raw or now - max(r["creation_timestamp"] for r in raw) / 1000 > STALE:
        raise RuntimeError(f"{coin}: Deribit's option quotes are missing or old")
    rows = []
    for r in raw:
        name = r["instrument_name"].split("-")  # BTC-18DEC26-50000-P
        if len(name) == 4 and name[0] == coin and r.get("mark_iv"):
            e = datetime.strptime(name[1], "%d%b%y").replace(hour=8, tzinfo=UTC).timestamp()
            rows.append({"name": r["instrument_name"], "expiry": e, "strike": float(name[2]), "call": name[3] == "C",
                         "iv": r["mark_iv"], "forward": r["underlying_price"], "bid": r.get("bid_price"),
                         "ask": r.get("ask_price"), "mark": r.get("mark_price")})
    return float(raw[0]["estimated_delivery_price"]), rows


# ── the account ──
def revalue(L: dict[str, Any], p: dict[str, Any], value: float) -> None:
    """Set what a structure is worth now, in dollars, and move the change into the account."""
    pnl = value - p["paid"] - p["fees"]
    L["equity"] += pnl - p["pnl"]
    key = f"{p['coin']} {p['kind']} {p['days']}d"
    L["coins"][key] = L["coins"].get(key, 0.0) + pnl - p["pnl"]
    p["value"], p["pnl"] = value, pnl


def mark(L: dict[str, Any], p: dict[str, Any], index: float, rows: dict[str, dict[str, Any]]) -> None:
    if gone := [x["name"] for x in p["legs"] if not (rows.get(x["name"]) or {}).get("mark")]:
        raise RuntimeError(f"no mark for {', '.join(gone)}")
    p["index"] = index
    revalue(L, p, p["qty"] * index * sum(x["sign"] * rows[x["name"]]["mark"] for x in p["legs"]))


def finish(L: dict[str, Any], p: dict[str, Any], now: float, why: str, price: float) -> None:
    L["book"].remove(p)
    L["trades"].append({k: p[k] for k in ("coin", "kind", "days", "side", "qty", "opened", "late_h", "legs")} | {
        "symbol": f"DERIBIT:{p['coin']}", "closed": now, "why": why, "price": price, "paid": round(p["paid"], 2),
        "fees": round(p["fees"], 2), "pnl": round(p["pnl"], 2)})


def settle(L: dict[str, Any], p: dict[str, Any], price: float) -> None:
    """Expiry at Deribit's delivery price; a leg in the money pays the delivery fee."""
    pay = [max(price - x["strike"] if x["call"] else x["strike"] - price, 0.0) for x in p["legs"]]
    cost = p["qty"] * sum(min(options.DFEE * price, options.CAP * v) for v in pay)
    p["fees"] += cost
    L["cost"] += cost
    revalue(L, p, p["qty"] * sum(x["sign"] * v for x, v in zip(p["legs"], pay, strict=True)))
    finish(L, p, p["expiry"], "expiry", price)


def close(L: dict[str, Any], p: dict[str, Any], index: float, rows: dict[str, dict[str, Any]], now: float) -> None:
    """The stop rule's exit: out at the quotes. A structure without good quotes stays, and is tried again the next day."""
    quotes = [rows[x["name"]] for x in p["legs"]]
    try:
        check_quotes(quotes)
    except options.Skip as e:
        return log.warning("vol regime: %s %s stays open (%s)", p["coin"], p["kind"], e)
    out = [q["bid"] if x["sign"] > 0 else q["ask"] for x, q in zip(p["legs"], quotes, strict=True)]
    fees = p["qty"] * index * sum(fee(v) for v in out)
    value = p["qty"] * index * sum(x["sign"] * v for x, v in zip(p["legs"], out, strict=True))
    p["fees"] += fees
    L["cost"] += fees + p["value"] - value
    revalue(L, p, value)
    finish(L, p, now, "stop rule", index)


def cash(L: dict[str, Any]) -> float:
    """Dollars that are not in options and not set aside for what the sold spreads can still pay out."""
    return L["equity"] - sum(p["value"] for p in L["book"]) - sum(p["held"] for p in L["book"])


def enter(L: dict[str, Any], coin: str, p: float, index: float, rows: list[dict[str, Any]], friday: date, now: float,
          equity: float) -> dict[str, Any]:
    """Open this Friday's structures of one coin. Returns what was opened and what was skipped, with the reason."""
    weights = {"buy": min(max(2 * (0.75 - p), 0.0), 1.0), "sell": min(max(2 * (p - 0.25), 0.0), 1.0)}
    done: dict[str, Any] = {"p": round(p, 4), "buy": round(weights["buy"], 4), "sell": round(weights["sell"], 4),
                            "opened": [], "skipped": []}
    listed = {r["expiry"] for r in rows if r["expiry"] > now}
    for side, kinds in pick(friday).items():
        for kind, days in kinds if weights[side] else []:
            label = f"{kind} {days}d"
            try:
                e = expiry(listed, friday, days)
                if e is None:
                    raise options.Skip("no Friday expiry near enough")
                xs = legs(kind, [r for r in rows if r["expiry"] == e], now)
                check_quotes(xs)
                want = equity * EXPO * weights[side] / len(kinds) * 7 / days / index
                qty = round(round(want / LOT[coin]) * LOT[coin], 1)
                if qty <= 0:
                    raise options.Skip(f"{want:.3f} {coin} is under half the smallest order")
                fills = [x["ask"] if x["sign"] > 0 else x["bid"] for x in xs]
                paid = qty * index * sum(x["sign"] * f for x, f in zip(xs, fills, strict=True))  # negative: a credit
                fees = qty * index * sum(fee(f) for f in fills)
                held = qty * width(xs) if side == "sell" else 0.0
                if cash(L) < paid + fees + held:
                    raise options.Skip("not enough free cash")
            except options.Skip as why:
                done["skipped"].append(f"{label}: {why}")
                continue
            pos = {"coin": coin, "kind": kind, "days": days, "side": "long" if side == "buy" else "short", "qty": qty,
                   "expiry": e, "opened": now, "late_h": round(now % options.DAY / 3600 - 12, 2), "index": index,
                   "entry_index": index, "paid": paid, "fees": fees, "held": held, "value": 0.0, "pnl": 0.0,
                   "legs": [{k: x[k] for k in ("name", "strike", "call", "sign", "bid", "ask", "mark", "iv")} | {"fill": f}
                            for x, f in zip(xs, fills, strict=True)]}
            L["book"].append(pos)
            mark(L, pos, index, {x["name"]: x for x in xs})
            L["cost"] -= pos["pnl"]  # on day one the loss is the spread and the fees
            done["opened"].append(f"{label}: {qty:g} {coin}")
    return done


# ── when ──
def at(day: date, seconds: int) -> float:
    return datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp() + seconds


def jobs(L: dict[str, Any], now: float) -> tuple[bool, bool, list[date]]:
    """(daily mark due, Friday entries due, Fridays that went by unseen)."""
    today, sec, seen = datetime.fromtimestamp(now, UTC).date(), now % options.DAY, {w["day"] for w in L["weeks"]}
    daily = sec >= MARK and (L["last"] is None or now // options.DAY > L["last"] // options.DAY) and not (
        L["killed"] and not L["book"])
    entry = today.weekday() == 4 and OPEN <= sec < LATEST and today.isoformat() not in seen and not L["killed"]
    missed, d = [], datetime.fromtimestamp(L["since"] or now, UTC).date()
    d += timedelta(days=(4 - d.weekday()) % 7)
    while at(d, LATEST) <= now and not L["killed"]:
        if (L["since"] or now) < at(d, LATEST) and d.isoformat() not in seen:
            missed.append(d)
        d += timedelta(days=7)
    return daily, entry, missed


def run(L: dict[str, Any], now: float, daily: bool, entry: bool) -> None:
    """Settle what expired, value the rest, apply the stop rule, open Friday's structures, write the day's line."""
    today = datetime.fromtimestamp(now, UTC).date()
    for p in [p for p in L["book"] if p["expiry"] <= now]:
        price = options.delivery(p["coin"], datetime.fromtimestamp(p["expiry"], UTC).date(), today)
        if price is None:
            raise RuntimeError(f"{p['coin']}: the delivery price is not published yet")
        settle(L, p, price)
    sheets = {c: chain(c, now) for c in COINS if entry or any(p["coin"] == c for p in L["book"])}
    by_name = {c: {r["name"]: r for r in rows} for c, (_, rows) in sheets.items()}
    for p in L["book"]:
        mark(L, p, sheets[p["coin"]][0], by_name[p["coin"]])
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = L["killed"] or now
    if L["killed"]:
        for p in list(L["book"]):
            close(L, p, sheets[p["coin"]][0], by_name[p["coin"]], now)
    elif entry:
        equity, week = L["equity"], {"day": today.isoformat(), "missed": False, "late_h": round(now % options.DAY / 3600 - 12, 2)}
        for c in COINS:
            week[c] = enter(L, c, place(options.dvol08(c, now), today), *sheets[c], today, now, equity)
        L["weeks"].append(week)
    if daily:
        before = L["days"][-1]["equity"] if L["days"] else fb.EQUITY0
        size = [(1 if p["side"] == "long" else -1) * p["qty"] * p["index"] / L["equity"] for p in L["book"]]
        L["since"], L["last"] = L["since"] or now, now
        L["days"].append({"day": today.isoformat(), "t": now, "equity": round(L["equity"], 2),
                          "ret_pct": round(100 * (L["equity"] / before - 1), 4),
                          "price": round(L["equity"] - before + L["cost"], 2), "funding": 0.0, "cost": round(L["cost"], 2),
                          "longs": sum(s > 0 for s in size), "shorts": sum(s < 0 for s in size),
                          "gross": round(sum(map(abs, size)), 4), "net": round(sum(size), 4)})
        L["cost"] = 0.0


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: a daily mark from 08:05 UTC, and the entries on Friday from 12:00 to 20:00 UTC."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        daily, entry, missed = jobs(L, now)
        work = (daily or entry) and now >= L["next_try"]
        if not (work or missed) or bot.lid_closed():
            return
        L["weeks"] += [{"day": d.isoformat(), "missed": True} for d in missed]
        if work:
            new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
            try:
                run(new, now, daily, entry)
                new["error"], new["next_try"], L = None, 0.0, new
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("vol regime paper job failed")
                L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + fb.RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus closed trades and the Friday log. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    held = [{"symbol": f"DERIBIT:{p['coin']}", "side": p["side"], "qty": p["qty"] if p["side"] == "long" else -p["qty"],
             "price": p["index"], "entry": p["entry_index"], "name": f"{p['kind']} {p['days']}d",
             "weight": round((1 if p["side"] == "long" else -1) * p["qty"] * p["index"] / L["equity"], 5),
             "expiry": p["expiry"], "opened": p["opened"], "late_h": p["late_h"], "pnl": round(p["pnl"], 2),
             "value": round(p["value"], 2), "held": round(p["held"], 2), "legs": p["legs"]} for p in L["book"]]
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT, "positions": held, "trades": L["trades"][-50:][::-1],
        "closed": len(L["trades"]), "weeks": L["weeks"][-20:], "missed_weeks": sum(w["missed"] for w in L["weeks"]),
        "free_cash": round(cash(L), 2)}

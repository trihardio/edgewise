"""Shared Coin Account on paper: eleven coin books held in one account, where opposite orders cancel and cost nothing (round 21, lab one_account).

It has no signal of its own. The review (`scripts/research/round21/review_one_account/report.md`) found that netting saves about 1 point a
year; the rest of the tested return is that of the eleven books, which were chosen on those same years.
- Each look reads the books' own `status()`, never their files for writing. Every book gets equal money: once a UTC day, and when a book joins,
  restarts or stops, its coins are scaled so that its account would be worth 1/N of this one. Between those moments its quantities are
  followed as they are, so price drift alone makes no trade.
- The account trades only the change in the sum of each contract. `BYBIT:` and `BINANCE:` contracts are different keys and never cancel.
- Costs as reviewed: 0.05% a side plus 0.02% (BTC, ETH, BNB, SOL, XRP), 1% (memecoins) or 0.10% (the rest) of slippage, and real funding.

THE CLOCK. The review trades at 4-hour steps, all books at once. Here the look after each 4-hour step marks the account, and a change in a book
is followed at the next look, about 30 seconds later. The five daily books of round 19 and 20 trade between 00:02 and 00:35 UTC, so they are taken
together when the last is done, or an hour after the first look of the day: over half the saving comes from these five. Stops and news
exits of the other six never wait for that. The first 150 seconds of an hour are left alone, until its funding is posted.

A BOOK THAT CANNOT BE READ IS NOT A BOOK THAT SOLD. A missing or broken ledger, or one just reset, reads as "not started": its last coins stay as
they are until it has traded again. A book in error or late still shows its last good positions, and those are followed. A running book
without positions is a real zero. A book stopped by its own halt rule is closed here and its money goes to the others.

`books` in the ledger holds each book's part in this account's coins, what it added and what its trades would have cost if sent alone; `apart`
minus `cost` is the saving. Own 100,000 USDT account in `shared_coins.json`, under the crypto bot's lock; nothing reaches an exchange. It must
run after the books it follows (`books.start` runs the rounds in order).
"""

from __future__ import annotations

import copy
import logging
import math
import time
from datetime import UTC, datetime
from typing import Any

from lemma.forwardtest import (
    big_money_lean,
    bot,
    bounce_short,
    flow_machine,
    flow_v2,
    listing_short,
    miner_all,
    ml_crypto,
    team_fund_exit,
    unlock_short,
    venue_fade,
)
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.screener.crypto import Bybit

log = logging.getLogger(__name__)
RULE, FILE = "crypto-shared-coin-account", "shared_coins.json"
MODULES = (flow_v2, flow_machine, ml_crypto, miner_all, bounce_short, listing_short, unlock_short, venue_fade, big_money_lean, team_fund_exit)
DAILY = {flow_v2.RULE: "Flow Book v2", flow_machine.RULE: "Flow Machine", ml_crypto.BOOK: "ML Book", ml_crypto.PICKER: "Winner Picker",
         miner_all.RULE: "Miner All"}
BOOKS = DAILY | {bounce_short.RULE: "Failed-bounce Short", listing_short.RULE: "Listing Short 2", unlock_short.RULE: "Unlock Jump Short",
                 venue_fade.RULE: "New-venue Fade", big_money_lean.RULE: "Big Money Lean", team_fund_exit.RULE: "Team & Fund Exit"}
HALT = 15.0          # percent under the peak; frozen 2026-12-24, before the first trade. The reviewer's worst fall was 3.5%
BAR, DAY = 14_400, 86_400
LAG = 150            # seconds an hour's funding stamp gets to be posted
HOLD = 3_600         # seconds the daily books wait for each other, from the first look of the UTC day
RETRY = 300
DUST = 1e-6          # USDT: what rounding leaves of two orders that cancel
TESTED = {"sharpe": 3.09, "year_pct": 22.8, "max_drawdown_pct": 3.5, "window": "2022-01 to 2026-11, falls on daily closes"}
# books: {rule: since, state, scale (coins here per coin there), qty (its coins here), asked_gross and asked_net (of its own equity),
# added (price and funding), apart (its trades' cost if sent alone), seen, lost (since when it cannot be read)}. px: last price of every coin a
# book holds, netted to zero or not. bar, sized: last 4-hour step marked and last UTC day of equal money.
BLANK: dict[str, Any] = fb.BLANK | {"books": {}, "px": {}, "bar": None, "sized": None, "apart": 0.0, "cost": 0.0, "opening_saved": None}
_first_look: dict[int, float] = {}


def side_cost(key: str) -> float:
    sym = key.split(":")[1].removesuffix(".P")
    return 5e-4 + (1e-2 if cn.meme(sym) else 2e-4 if sym in fb.MAJORS else 1e-3)


# ── the books ──
def asks() -> dict[str, dict[str, Any]]:
    """{rule: status} of every book whose ledger is known. A book left out keeps its last coins."""
    out = {}
    for m in MODULES:
        try:
            got = m.status()
            for s in got if isinstance(got, list) else [got]:
                numbers = [s["equity"], *(p[k] for p in s["positions"] for k in ("qty", "price"))]
                if s["rule"] in BOOKS and s["since"] and s["equity"] > 0 and all(math.isfinite(x) for x in numbers):
                    out[s["rule"]] = s
        except Exception:  # one broken ledger must not stop the account, and must not read as an empty one
            log.exception("shared coins: %s not read", m.__name__)
    return out


def coins(s: dict[str, Any]) -> dict[str, float]:
    """A book's quantities by contract; none when its own halt rule closed it."""
    out: dict[str, float] = {}
    for p in s["positions"] if s["state"] != "killed" else []:
        out[p["symbol"]] = out.get(p["symbol"], 0.0) + p["qty"]
    return out


def waiting(found: dict[str, dict[str, Any]], now: float) -> bool:
    """Is a daily book still to trade today? A book that fails tries again after 15 minutes, so all wait up to HOLD."""
    today = int(now // DAY)
    if today not in _first_look:
        _first_look.clear()
        _first_look[today] = now
    late = any(s["state"] == "running" and (not s["days"] or s["days"][-1]["t"] < today * DAY) for r, s in found.items() if r in DAILY)
    return late and now - _first_look[today] < HOLD


def changed(L: dict[str, Any], rule: str, s: dict[str, Any]) -> str | None:
    """'size' when the money must be shared out again (a book joined, restarted or stopped), 'coins' when only its coins differ."""
    old = L["books"].get(rule)
    if old is None:
        return "size"
    if old["since"] != s["since"] or (old["state"] == "killed") != (s["state"] == "killed"):
        return "size"
    return "coins" if {k: q * old["scale"] for k, q in coins(s).items() if q} != old["qty"] else None


# ── the account ──
def prices(keys: set[str]) -> dict[str, float]:
    px = {f"BINANCE:{s}.P": p for s, p in fb.prices().items()}
    if any(k.startswith("BYBIT:") for k in keys):
        px |= {f"BYBIT:{s}.P": t["last"] for s, t in Bybit().tickers().items() if t["last"]}
    return px


def funding(keys: set[str], since: float, now: float) -> dict[str, list[tuple[float, float | None]]]:
    """{contract: [(rate, mark price)]} stamped after `since` and up to `now`. Stamps are only ever on the hour."""
    if not keys or now // 3600 == since // 3600:
        return {}
    raw = {k.split(":")[1].removesuffix(".P"): k for k in keys if k.startswith("BINANCE:")}
    out = {raw[s]: [(float(r["fundingRate"]), float(r.get("markPrice") or 0) or None) for r in rows if since < r["fundingTime"] / 1000 <= now]
           for s, rows in fb.paid(list(raw), since, now).items()}
    for k in keys - set(raw.values()):
        out[k] = [(rate, None) for ms, rate in listing_short.funding("bybit", k.split(":")[1].removesuffix(".P"), int(since * 1000) + 1, int(now * 1000))
                  if since < ms / 1000 <= now]
    return out


def settle(L: dict[str, Any], px: dict[str, float], stamps: dict[str, list[tuple[float, float | None]]]) -> dict[str, float]:
    """Mark every contract to `px` and book its funding, in the account and in the part of each book. Returns the account's price and funding."""
    move = {k: px.get(k, old) - old for k, old in L["px"].items()}  # a delisted coin keeps its last price
    paid = {k: sum(rate * (mark or L["px"][k]) for rate, mark in stamps.get(k, [])) for k in L["px"]}
    for b in L["books"].values():
        b["added"] += sum(q * (move[k] - paid[k]) for k, q in b["qty"].items())
    out = {"price": 0.0, "funding": 0.0}
    for k, p in L["positions"].items():
        out["price"] += p["qty"] * move[k]
        out["funding"] -= p["qty"] * paid[k]
        L["coins"][k] = L["coins"].get(k, 0.0) + p["qty"] * (move[k] - paid[k])
    L["px"] = {k: px.get(k, old) for k, old in L["px"].items()}
    L["equity"] += out["price"] + out["funding"]
    return out


def follow(L: dict[str, Any], found: dict[str, dict[str, Any]], px: dict[str, float], size: bool, now: float) -> dict[str, dict[str, float]]:
    """Take the known books' coins into their parts of the account; returns every book's part as it was before."""
    before = {r: b["qty"] for r, b in L["books"].items()}
    for r, s in found.items():
        blank = {"scale": 0.0, "qty": {}, "asked_gross": 0.0, "asked_net": 0.0, "added": 0.0, "apart": 0.0}
        L["books"][r] = blank | L["books"].get(r, {}) | {"since": s["since"], "state": s["state"], "seen": now, "lost": None}
    n = sum(b["state"] != "killed" for b in L["books"].values())  # a book that cannot be read still has its money
    for r, s in found.items():
        b, held = L["books"][r], coins(s)
        for p in s["positions"]:  # a contract that is not on the price list: the price its own book had
            L["px"][p["symbol"]] = px.get(p["symbol"], L["px"].get(p["symbol"], p["price"]))
        worth = s["equity"] + sum(p["qty"] * (L["px"][p["symbol"]] - p["price"]) for p in s["positions"])
        if size and s["state"] != "killed" and worth > 0:
            b["scale"] = L["equity"] / n / worth
        b["qty"] = {k: q * b["scale"] for k, q in held.items() if q}
        if worth > 0:
            asked = [q * L["px"][k] / worth for k, q in held.items()]
            b["asked_gross"], b["asked_net"] = round(sum(map(abs, asked)), 4), round(sum(asked), 4)
    return before


def trade(L: dict[str, Any], before: dict[str, dict[str, float]]) -> tuple[float, float]:
    """Move the account to the sum of the parts. Returns the cost paid, and the cost of the same trades sent book by book."""
    apart, total = 0.0, {}
    for r, b in L["books"].items():
        old = before.get(r, {})
        c = sum(abs(b["qty"].get(k, 0.0) - old.get(k, 0.0)) * L["px"][k] * side_cost(k) for k in {*b["qty"], *old})
        b["apart"] += c
        apart += c
        for k, q in b["qty"].items():
            total[k] = total.get(k, 0.0) + q
    cost, eq = 0.0, L["equity"]
    for k in {*total, *L["positions"]}:
        c = abs(total.get(k, 0.0) - L["positions"].get(k, {"qty": 0.0})["qty"]) * L["px"][k] * side_cost(k)
        cost += c
        L["coins"][k] = L["coins"].get(k, 0.0) - c
    L["positions"] = {k: {"qty": q, "price": L["px"][k], "weight": round(q * L["px"][k] / eq, 5)}
                      for k, q in sorted(total.items()) if abs(q * L["px"][k]) > DUST}
    held = {k for b in L["books"].values() for k in b["qty"]}
    L["px"] = {k: p for k, p in L["px"].items() if k in held}
    L["equity"] -= cost
    L["cost"] += cost
    L["apart"] += apart
    return cost, apart


def note(L: dict[str, Any], got: dict[str, float], cost: float, apart: float, now: float) -> None:
    """One line a UTC day, brought up to date at every look that did something."""
    day = datetime.fromtimestamp(now, UTC).date().isoformat()
    if not L["days"] or L["days"][-1]["day"] != day:
        L["days"].append({"day": day, "price": 0.0, "funding": 0.0, "cost": 0.0, "saved": 0.0})
    d, start = L["days"][-1], L["days"][-2]["equity"] if len(L["days"]) > 1 else fb.EQUITY0
    for k, v in {**got, "cost": cost, "saved": apart - cost}.items():
        d[k] = round(d[k] + v, 4)
    w = [p["weight"] for p in L["positions"].values()]
    d |= {"t": now, "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / start - 1), 4), "longs": sum(x > 0 for x in w),
          "shorts": sum(x < 0 for x in w), "gross": round(sum(map(abs, w)), 4), "net": round(sum(w), 4)}
    L["days"][-1] = d


def step(L: dict[str, Any], found: dict[str, dict[str, Any]], wait: bool, now: float) -> None:
    """Mark, book the funding, check the stop rule, then follow the books. With `wait` the daily books keep their last coins."""
    use = {r: s for r, s in found.items() if not (wait and r in DAILY)}
    keys = set(L["px"])
    px = prices(keys | {p["symbol"] for s in use.values() for p in s["positions"]})
    got = settle(L, px, funding(keys, L["last"] or now, now))
    L["peak"] = max(L["peak"], L["equity"])
    today, before = int(now // DAY), {r: b["qty"] for r, b in L["books"].items()}
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        for b in L["books"].values():
            b["qty"] = {}
    else:
        daily = not wait and L["sized"] != today
        size = daily or any(changed(L, r, s) == "size" for r, s in use.items())
        before = follow(L, use, px, size, now)
        L["sized"] = today if daily else L["sized"]
    for r, b in L["books"].items():
        if r not in found:
            b["lost"] = b["lost"] or now
    cost, apart = trade(L, before)
    if L["opening_saved"] is None:
        L["opening_saved"] = apart - cost
    L["since"], L["last"], L["bar"] = L["since"] or now, now, int(now // BAR)
    note(L, got, cost, apart, now)


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call. Without a change in a book it uses the network once every 4 hours."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    if now % 3600 < LAG:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if L["killed"] or now < L["next_try"]:
            return
        found = asks()
        wait = waiting(found, now)
        if not L["since"] and (wait or not found):  # it opens with the daily books of today, not with yesterday's
            return
        due = L["bar"] != int(now // BAR) or (not wait and L["sized"] != int(now // DAY))
        if not (due or any(changed(L, r, s) for r, s in found.items() if not (wait and r in DAILY))) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            step(new, found, wait, now)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("shared coin account paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the saving and each book's part. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    n = sum(b["state"] != "killed" for b in L["books"].values())
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "WIN", "venue": "crypto", "halt_pct": HALT,
        "positions": [{"symbol": k, "side": "long" if p["qty"] > 0 else "short", **p}
                      for k, p in sorted(L["positions"].items(), key=lambda kv: -abs(kv[1]["weight"]))],
        "saving": {"saved": round(L["apart"] - L["cost"], 2), "of_which_opening": round(L["opening_saved"] or 0.0, 2),
                   "cost_apart": round(L["apart"], 2), "cost_paid": round(L["cost"], 2)},
        "books": [{"rule": r, "name": BOOKS[r], "state": "not readable, last coins kept" if b["lost"] else b["state"], "lost_since": b["lost"],
                   "share": round(1 / n, 4) if b["state"] != "killed" else 0.0, "coins": len(b["qty"]),
                   **{k: b[k] for k in ("asked_gross", "asked_net", "seen")},
                   "added": round(b["added"] - b["apart"], 2), "cost_apart": round(b["apart"], 2)}
                  for r, b in L["books"].items()]}

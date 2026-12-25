"""Small Coin Carry, best five versions, on paper: small_coin_carry.py with five settings in one account (round 23, lab all_versions).

The rule is the reviewer's rebuild, `scripts/research/round23/review_all_versions/cx.py`: tests/test_small_coin_carry_five.py runs both on the same
real days. Pairs, costs, signals, swaps, the daily look and the ledger are small_coin_carry.py's own code. What differs:
- Five versions instead of one: the best of 72 by mean return over T-bills on all years before (`config/round23/small_coin_carry_five.json`, made by
  `scripts/research/round23/wire_small_coin_carry_five.py`). Each sizes its pairs from a fifth of the whole account.
- The margin of an exchange is tested on the pairs of all five together. What one version sells and another buys of the same pair on one day is not
  traded: the account pays for the difference only. A pair's own record keeps its full cost, the saving is the account's.
- A version that is not among the five of a new year closes its pairs on the first look of that year.
- When a leg stops trading, both legs are closed at the last close, not at the prices of the look before. An exchange that no longer
  gives the bars of a removed market leaves only the look before.

It is the same bet as Small Coin Carry, not a second one, and no tested number holds the failure of an exchange. Its own 100,000 USDT account in
`small_coin_carry_five.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import json
import urllib.error
from collections import Counter
from collections.abc import Callable
from functools import cache
from types import FunctionType
from typing import Any

from lemma.forwardtest import bot
from lemma.forwardtest import small_coin_carry as sc

RULE, FILE = "crypto-small-coin-carry-five", "small_coin_carry_five.json"
CONFIG = json.loads((bot.ROOT / "config/round23/small_coin_carry_five.json").read_text(encoding="utf-8"))
# The stop is small_coin_carry's 15% under the peak, the least a book gets: 1.25 x the review's worst fall of 5.2% is 6.5.
TESTED = {"sharpe": 4.8, "year_pct": 17.8, "max_drawdown_pct": 5.2, "window": "2021-01 to 2026-12-20"}


def using(f: Callable[..., Any], **mine: Any) -> Callable[..., Any]:
    """A function of small_coin_carry.py that finds this account's names in place of its own; the live book's module is not touched."""
    return FunctionType(f.__code__, vars(sc) | mine, f.__name__, f.__defaults__, f.__closure__)


def pick(now: float) -> list[dict[str, Any]]:
    """The five of this year. A year without its pick is an error: the ranking has to be made again each January."""
    year = str(sc.datetime.fromtimestamp(now, sc.UTC).year)
    if year not in CONFIG["picks"]:
        raise RuntimeError(f"no versions picked for {year}: run scripts/research/round23/wire_small_coin_carry_five.py")
    return CONFIG["picks"][year]


def name(rule: dict[str, Any]) -> str:
    return f"{rule['n']}d {rule['slots']} places, hold {rule['hold']}, leave {rule['leave']}{', swap' if rule['swap'] else ''}"


def ended(kind: str, venue: str, sym: str, since: float, now: float) -> tuple[list[tuple[float, ...]], list[tuple[int, float]]]:
    """(bars with trades, funding) of a market that left the list, from the day of the last look on. Empty where the exchange has forgotten it."""
    try:
        rows = (sc.spot_days if kind == "spot" else sc.perp_days)(venue, sym, int(since // sc.DAY))
        paid = sc.stamps(venue, [sym], since, now)[sym] if kind == "perp" else []
    except urllib.error.HTTPError as e:            # only the answers for an unknown name; Hyperliquid's is a 500. Anything else is tried again
        if e.code not in ((500,) if venue == "hyperliquid" else (400, 404)):
            raise
        return [], []
    except RuntimeError as e:
        if "Invalid" not in str(e) and "Not supported" not in str(e):  # Bybit's words
            raise
        return [], []
    return [r for _, r in sorted(rows.items()) if r[-1] > 0], paid


def find(spot: dict[str, Any], perp: dict[str, Any], held: list[dict[str, Any]], rules: list[dict[str, Any]], rate: float, now: float,
         since: float) -> dict[str, Any]:
    """small_coin_carry's find for every version, each list read once. `sig` by length of the funding mean, `best` with (n, hold) as a sixth field,
    `last`: {(kind, exchange, coin): the last close} of held legs that no longer trade."""
    first = min([(int(now // sc.DAY) - max(r["n"] for r in rules)) * sc.DAY, *(h["paid"] for h in held)]) + 60
    slow = using(sc.stamps, hyper=using(sc.hyper, HYPER_EVERY=1.9))  # 14 days of funding cost Hyperliquid more a request than the live book's 7
    paid = cache(lambda p, syms: slow(p, list(syms), first, now))
    one = using(sc.find, stamps=lambda p, syms, *_: paid(p, tuple(syms)), perp_days=cache(sc.perp_days), spot_days=cache(sc.spot_days))
    out: dict[str, Any] = {"sig": {}, "best": [], "last": {}}
    for n, hold in sorted({(r["n"], r["hold"]) for r in rules}):
        F = one(spot, perp, held, {"n": n, "hold": hold}, rate, now, since)
        out["sig"][n] = F["sig"]
        out["best"] += [(*e, (n, hold)) for e in F["best"]]
        out["rows"], out["high"] = F["rows"], F["high"]
    for h in held:
        for kind, venue, book in (("spot", h["s"], spot), ("perp", h["p"], perp)):
            if h["c"] not in book[venue] and (kind, venue, h["c"]) not in out["last"]:
                sym, m = h["legs"][kind]
                rows, paid_last = ended(kind, venue, sym, since, now)
                if rows:
                    out["last"][kind, venue, h["c"]] = rows[-1][-2] / m
                    if kind == "perp":
                        out["high"][venue, h["c"]], out["rows"][venue, h["c"]] = max(r[0] for r in rows) / m, paid_last
    return out


def settle(L: dict[str, Any], spot: dict[str, Any], perp: dict[str, Any], F: dict[str, Any], now: float) -> None:
    """small_coin_carry's settle, with the last close as the price of a leg that is gone. Without one it closes at the look before, as there."""
    books = {"spot": {v: dict(t) for v, t in spot.items()}, "perp": {v: dict(t) for v, t in perp.items()}}
    gone = [h for h in L["pairs"] if h["c"] not in spot[h["s"]] or h["c"] not in perp[h["p"]]]
    for (kind, venue, c), price in F["last"].items():
        books[kind][venue].setdefault(c, {"price": price})
    sc.settle(L, books["spot"], books["perp"], F, now)
    for h in gone:
        if any(h is x for x in L["pairs"]):
            fee = sc.finish(L, h, now, "a leg stopped trading")
            L["equity"], L["cost"] = L["equity"] - fee, L["cost"] + fee


def trade(L: dict[str, Any], spot: dict[str, Any], perp: dict[str, Any], F: dict[str, Any], rules: list[dict[str, Any]], rate: float,
          now: float) -> None:
    """Every version trades a fifth of the account with small_coin_carry's own code; then the account pays for the sum of their trades."""
    eq, moved, pairs = L["equity"], Counter(), []

    def count(hs: list[dict[str, Any]], sign: int) -> None:
        for h in hs:
            moved[h["s"], h["p"], h["c"]] += sign * h["q"] * h["S"]

    count(L["pairs"], -1)
    for h in [h for h in L["pairs"] if h["v"] not in map(name, rules)]:
        sc.finish(L, h, now, "its version was not picked again")
    for r in rules:
        part = L | {"equity": eq / len(rules), "pairs": [h for h in L["pairs"] if h["v"] == name(r)]}
        best = [e[:5] for e in F["best"] if e[5] == (r["n"], r["hold"])]
        sc.trade(part, spot, perp, F | {"sig": F["sig"][r["n"]], "best": best}, r, rate, now)
        for h in part["pairs"]:
            h["v"], a, b = name(r), spot[h["s"]][h["c"]], perp[h["p"]][h["c"]]
            h["legs"] = {"spot": [a["sym"], a["m"]], "perp": [b["sym"], b["m"]]}
        pairs += part["pairs"]
    count(pairs, 1)
    fee = sum(sc.trip(*k) * abs(x) for k, x in moved.items())
    L["pairs"], L["equity"], L["cost"] = pairs, eq - fee, L["cost"] + fee


def apply(*a: Any) -> None:
    using(sc.apply, settle=settle, trade=trade)(*a)


def look(L: dict[str, Any], now: float) -> None:
    using(sc.look, pick=pick, find=find, apply=apply)(L, now)


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one look a UTC day, from 00:05."""
    using(sc.tick, FILE=FILE, look=look)(now)


def status() -> dict[str, Any]:
    """small_coin_carry's status, with the five versions' parts of one leg added up."""
    s = using(sc.status, FILE=FILE, RULE=RULE, TESTED=TESTED)()
    legs: dict[str, dict[str, Any]] = {}
    for p in s["positions"]:
        leg = legs.setdefault(p["symbol"], p | {"qty": 0.0, "weight": 0.0})
        leg["qty"], leg["weight"] = leg["qty"] + p["qty"], round(leg["weight"] + p["weight"], 5)
    return s | {"positions": sorted(legs.values(), key=lambda p: -abs(p["weight"]))}

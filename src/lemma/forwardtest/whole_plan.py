"""The Whole Plan on paper (round 23, portfolio lab): what the pieces of the reviewed "aggressive" account make together.

It places no order and keeps no file. Every look reads the ledgers of the six accounts that already run, which keep all their days, and adds up their
daily returns with the plan's shares (config/round23/whole_plan.json). So a day that a piece books late or corrects lands on its own date.

- Coins are 34.6% of the money at size 2. Coin Desk runs at size 1 with half its money in Treasury bills, so its own return is not used: its trades
  (price, funding and cost) count twice, and the bill rate counts on the 40% of the coin money that the plan keeps off the exchanges.
- The two IDX accounts earn nothing on idle rupiah; Engine A and US Desk earn bills on theirs inside their own returns. No money is left over.
- Nasdaq Day Half comes on top, by day, on the free margin of the US money, and earns no interest. The plan's rule for its size is
  (1 - margin used) / 30%, at most 1. Neither US account borrows, so with the plan's margin rates (Engine A 90%, US Desk 50%) at most 59% is in use
  and the size is always 1. tests/test_whole_plan.py checks that for every set of shares.
- The shares are the same every day. The reviewed plan evens out inside a market daily and between the markets each January.

A date counts once every piece that had a session has looked at it, or after three days; then a missing piece counts zero until it comes. A piece that
stopped for good counts as cash. Returns are in each market's own money: the rupiah's own move is left out. Nothing here models moving money, tax, a
margin call or an exchange that fails.
"""

from __future__ import annotations

import json
import time
from collections import defaultdict
from datetime import UTC, date, datetime
from functools import lru_cache
from typing import Any

import numpy as np

from lemma.forwardtest import (
    bot,
    coin_desk,
    idx_neural_six,
    idx_vote_band,
    nq_day_shares,
    us_desk,
    us_engine,
)
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import stock_book as sb

RULE = "whole-plan"
CONFIG = bot.ROOT / "config/round23/whole_plan.json"
EQUITY0, WAIT = 100_000.0, 3  # dollars; days a date waits for a late piece
PIECES = {  # rule -> name, ledger, venue
    coin_desk.RULE: ("Coin Desk", coin_desk.FILE, "crypto"),
    **{b.rule: (name, b.file, b.venue) for name, b in (
        ("IDX Vote Book, Wide Band", idx_vote_band.BOOK), ("Neural Three, Average of Six", idx_neural_six.BOOK),
        ("Leveraged Engine A", us_engine.A), ("US Desk", us_desk.BOOK), ("Nasdaq Day Half", nq_day_shares.DAY))}}
TESTED = {"year_pct": 66.3, "sharpe": 4.47, "max_drawdown_pct": 6.9, "window": "2022-01 to 2026-11",
          "note": "The reviewer's corrected account. Do not expect it again: the pieces were chosen after seeing these years. It set new shares each "
                  "January; with today's shares on every day, as here, the same years give 59.1% a year and a worst fall of 5.6%"}


@lru_cache(maxsize=1)
def shares() -> dict[str, dict[str, float]]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))["shares"]


def coin_days(days: list[dict[str, Any]]) -> list[tuple[str, dict[str, float]]]:
    """Coin Desk's trades without its interest and transfers, and what a dollar in bills earned, by day."""
    out, equity, bills = [], fb.EQUITY0, 0.0
    for d in days:
        out.append((d["day"], {coin_desk.RULE: (d["price"] + d["funding"] - d["cost"]) / equity, "bills": d["interest"] / bills if bills > 0 else 0.0}))
        equity, bills = d["equity"], d["equity"] - d["on_exchanges"]
    return out


def behind(rule: str, L: dict[str, Any], day: str) -> bool:
    """Had it a session on `day` that it has not looked at yet? A Jakarta holiday passes once the account has seen that it was one."""
    venue = PIECES[rule][2]
    looked = max(L["checked"] or "", L["days"][-1]["day"] if L["days"] else "")
    return looked < day and not sb.L_done(L) and (venue == "crypto" or sb.trades(venue, date.fromisoformat(day)))


def add_up(ledgers: dict[str, dict[str, Any]], today: date) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """The account's days, and the pieces that were counted as zero because they had not looked yet, with the first such date."""
    got: dict[str, dict[str, float]] = defaultdict(dict)
    for rule, L in ledgers.items():
        for day, r in coin_days(L["days"]) if rule == coin_desk.RULE else [(d["day"], {rule: d["ret_pct"] / 100}) for d in L["days"]]:
            got[day] |= r
    out, equity, missing = [], EQUITY0, dict[str, str]()
    for day in sorted(d for d in got if d >= min(shares())):
        late = [r for r, L in ledgers.items() if behind(r, L, day)]
        if late and (today - date.fromisoformat(day)).days < WAIT:
            break
        for r in late:
            missing.setdefault(r, day)
        share = shares()[max(d for d in shares() if d <= day)]
        parts = {k: 100 * share[k] * r for k, r in got[day].items()}
        equity *= 1 + sum(parts.values()) / 100
        out.append({"day": day, "equity": round(equity, 2), "ret_pct": round(sum(parts.values()), 4), "parts": {k: round(x, 4) for k, x in parts.items()}})
    return out, missing


def status(now: float | None = None) -> dict[str, Any]:
    """For the API, with the fields of `stock_book.status`. All days, not the last 90: there is no ledger to read the rest from.
    `parts` of a day and `added` of a piece are percent of the whole account."""
    today = datetime.fromtimestamp(time.time() if now is None else now, UTC).date()
    ledgers = {r: bot._read(file, sb.BLANK, "idx" if venue == "idx" else "crypto") for r, (_, file, venue) in PIECES.items()}
    days, missing = add_up(ledgers, today)
    eq = np.array([EQUITY0, *(d["equity"] for d in days)])
    stopped = {r: L["days"][-1]["day"] for r, L in ledgers.items() if sb.L_done(L) and L["days"]}
    broken = next((L["error"] for L in ledgers.values() if (L["error"] or "").startswith(bot.BROKEN)), None)
    gone = "; ".join(f"{PIECES[r][0]} has no result for {day} and counts as zero" for r, day in missing.items())
    note = "".join(f"{PIECES[r][0]} stopped for good on {day} and counts as cash since then. " for r, day in stopped.items())
    return {"rule": RULE, "tier": "MOONSHOT", "venue": "mixed", "currency": "USD",
            "since": datetime.fromisoformat(min(shares())).replace(tzinfo=UTC).timestamp() if days else None, "state": "running" if days else "waiting",
            "error": broken or (f"RuntimeError: {gone}" if gone else None), "next_try": 0.0, "late": 0, "missed": False,
            "equity": round(float(eq[-1]), 2), "equity0": EQUITY0, "return_pct": round(100 * (eq[-1] / EQUITY0 - 1), 3), "halt_pct": None,
            "max_drawdown_pct": round(float(100 * (1 - eq / np.maximum.accumulate(eq)).max()), 3), "closed": None, "win_pct": None,
            "tested": TESTED | {"note": note + TESTED["note"]}, "positions": [], "orders": [], "made": None, "trades": [], "days": days,
            "books": [{"rule": r, "name": name, "state": "stopped" if r in stopped else "running" if ledgers[r]["since"] else "waiting",
                       "stopped": stopped.get(r), "missing_since": missing.get(r),
                       "added": round(sum(d["parts"].get(r, 0.0) + (d["parts"].get("bills", 0.0) if r == coin_desk.RULE else 0.0) for d in days), 3)}
                      for r, (name, _, _) in PIECES.items()]}

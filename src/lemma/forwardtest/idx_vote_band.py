"""IDX Vote Book, wide band (round 23, lab costs_stocks, as rebuilt by its reviewer): the same voters, plans and targets as
`idx_vote_early`, which runs on beside it, with fewer and smaller trades.

A name already held is left alone until it is more than 2.5% of the account away from its target, and is then traded only back to that
edge, not to the target. A new name is bought in full once its target passes 2.5%. A name nobody wants is sold in full. So a name, whose
target is 10% at most, can sit at 12.5%.

Everything up to the target is `idx_vote_early.decide`, the voters' saved state included: whichever account looks first plays them on.
The evening knows only the closing prices, so what to trade is settled there, and an open that jumps past the edge must not turn the
order around: a trim may not spend money, and an addition is a plain purchase of a fixed sum. The reviewer's own live form lets the open
settle that sum too; fixing it costs 0.3 points a year in his simulator (33.5% against 33.8%).
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from lemma.forwardtest import idx_vote_early as ie
from lemma.forwardtest import stock_book as sb

BAND = 0.025  # January's choice for 2027, and that of every January since 2015. The next choice is due in January 2028


def to_edge(todo: list[dict[str, Any]], ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """The orders of `idx_vote_early`, which trade to the target past a band of 1%, turned into trades to the edge of the wide band."""
    out = []
    for o in todo:
        p = ledger["positions"].get(o["sym"])
        if "sell" in o:
            out.append((-1.0, o))
            continue
        gap = o["to"] - (p["qty"] * p["price"] / ledger["equity"] if p else 0.0)
        if gap < -BAND:
            out.append((gap, o | {"to": round(o["to"] + BAND, 5), "max_value": 0.0}))
        elif gap > BAND and p:
            out.append((gap - BAND, {k: v for k, v in o.items() if k != "to"} | {"buy": round(gap - BAND, 5)}))
        elif gap > BAND:
            out.append((gap, o))
        elif any(w["sym"] == o["sym"] and w.get("waits") for w in ledger["orders"]):  # an order for nothing replaces the waiting sale
            out.append((0.0, {"sym": o["sym"], "buy": 0.0, "at": "open", "why": "close enough to its target, the waiting sale is off"}))
    return [o for _, o in sorted(out, key=lambda x: (x[0] >= 0, -abs(x[0])))]


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    return to_edge(ie.decide(session, ledger), ledger)


# The reviewer's live form with his bands and nothing earned on idle rupiah. With interest, as reviewed: 36.0% a year, 2.55, 17.2%.
# Stop rule: 1.25 x the worst fall. Set on 2026-12-25, before the first trade.
BOOK = sb.Book(rule="idx-vote-book-band", file="idx_vote_band.json", venue="idx", decide=decide, halt_pct=22, tier="WIN", equity0=1e8,
               tested={"year_pct": 33.8, "sharpe": 2.41, "max_drawdown_pct": 17.3,
                       "window": "2011-01 to 2026-12-21, reviewer's rebuild, no interest on idle rupiah"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)

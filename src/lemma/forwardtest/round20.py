"""The strategies that survived round 20, each on its own paper account (scripts/research/round20/STATE.md). `books.start` runs them."""

from __future__ import annotations

from typing import Any

from lemma.forwardtest import (
    as_one_seller,
    crash_net,
    idx_vote,
    miner_all,
    quarter_opener,
    small_coin_carry,
    weekend_snapback,
)
from lemma.forwardtest.round19 import run

CRYPTO = (crash_net, weekend_snapback, as_one_seller, small_coin_carry, miner_all)  # last: the slow morning reads
STOCKS = {"idx": (idx_vote, quarter_opener)}


def tick() -> None:
    run((*CRYPTO, *STOCKS["idx"]))


def status(market: str) -> list[dict[str, Any]]:
    """Every book of this market, WIN first."""
    return sorted((m.status() for m in (STOCKS["idx"] if market == "idx" else CRYPTO)), key=lambda s: s["tier"] != "WIN")

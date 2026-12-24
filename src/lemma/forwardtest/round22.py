"""The strategies that survived round 22, each on its own paper account (scripts/research/round22/STATE.md). `books.start` runs them."""

from __future__ import annotations

from typing import Any

from lemma.forwardtest import (
    coin_pick_book,
    crash_net_all,
    filing_drift_fresh,
    gate_crowd,
    idx_vote_early,
    lean_all,
    nq_day_book,
    venue_fade_all,
    weekend_snapback_exits,
    weekend_snapback_late,
)
from lemma.forwardtest.round19 import run

CRYPTO: tuple[Any, ...] = (gate_crowd, lean_all, coin_pick_book, venue_fade_all, crash_net_all, weekend_snapback_exits,
                            weekend_snapback_late)
STOCKS: dict[str, tuple[Any, ...]] = {"idx": (idx_vote_early,), "us": (nq_day_book, filing_drift_fresh)}


def tick() -> None:
    run((*CRYPTO, *STOCKS["idx"], *STOCKS["us"]))


def status(market: str) -> list[dict[str, Any]]:
    """Every book of this market, WIN first. The US books run under the crypto bot's Play, as in rounds 19 to 21."""
    got = [m.status() for m in (STOCKS["idx"] if market == "idx" else (*CRYPTO, *STOCKS["us"]))]
    flat = [s for one in got for s in (one if isinstance(one, list) else [one])]  # a module may give a list, as in round 21
    return sorted(flat, key=lambda s: s["tier"] != "WIN")

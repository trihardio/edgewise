"""The strategies that survived round 23, each on its own paper account (scripts/research/round23/STATE.md). `books.start` runs them."""

from __future__ import annotations

from typing import Any

from lemma.forwardtest import (
    coin_desk,
    fix_clock,
    idx_neural_six,
    idx_recovery,
    idx_vote_band,
    nq_day_shares,
    small_coin_carry_five,
    us_desk,
    whole_plan,
)
from lemma.forwardtest.round19 import run

CRYPTO: tuple[Any, ...] = (coin_desk, small_coin_carry_five)
STOCKS: dict[str, tuple[Any, ...]] = {"idx": (idx_vote_band, idx_neural_six, idx_recovery), "us": (nq_day_shares, fix_clock, us_desk)}


def tick() -> None:
    run((*CRYPTO, *STOCKS["idx"], *STOCKS["us"]))


def status(market: str) -> list[dict[str, Any]]:
    """Every book of this market, WIN first. The US books run under the crypto bot's Play, as in rounds 19 to 22."""
    got = [m.status() for m in (STOCKS["idx"] if market == "idx" else (*CRYPTO, *STOCKS["us"], whole_plan))]  # whole_plan only adds the others up: it has no tick
    flat = [s for one in got for s in (one if isinstance(one, list) else [one])]  # a module may give a list, as in round 21
    return sorted(flat, key=lambda s: s["tier"] != "WIN")

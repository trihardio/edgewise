"""The strategies that survived round 20, each on its own paper account (scripts/research/round20/STATE.md). `books.start` runs them."""

from __future__ import annotations

from typing import Any

from lemma.forwardtest import (
    as_one_seller,
    big_money_lean,
    crash_net,
    filing_drift,
    idx_vote,
    kickoff_short,
    miner_all,
    prize_fade,
    quarter_opener,
    small_coin_carry,
    team_fund_exit,
    tw_sales,
    upgrade_fade,
    us_shield,
    watched_winners,
    weekend_snapback,
)
from lemma.forwardtest.round19 import run

# First the one with ten minutes before a match, last the slow morning reads.
CRYPTO = (kickoff_short, crash_net, weekend_snapback, team_fund_exit, prize_fade, upgrade_fade, as_one_seller, small_coin_carry, miner_all,
          big_money_lean)
STOCKS = {"idx": (idx_vote, quarter_opener), "us": (us_shield, filing_drift, tw_sales, watched_winners)}  # last: it reads for an hour


def tick() -> None:
    run((*CRYPTO, *STOCKS["idx"], *STOCKS["us"]))


def status(market: str) -> list[dict[str, Any]]:
    """Every book of this market, WIN first. The US, Taiwan and three-market books run under the crypto bot's Play, as in round 19."""
    got = [m.status() for m in (STOCKS["idx"] if market == "idx" else (*CRYPTO, *STOCKS["us"]))]
    flat = [s for one in got for s in (one if isinstance(one, list) else [one])]  # a module with two accounts gives a list
    return sorted(flat, key=lambda s: s["tier"] != "WIN")

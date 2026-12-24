"""The strategies that survived round 21, each on its own paper account (scripts/research/round21/STATE.md). `books.start` runs them."""

from __future__ import annotations

from importlib import import_module
from importlib.util import find_spec
from typing import Any

from lemma.forwardtest import (
    auction_clock,
    calm_bulls,
    coin_ban,
    crowd_clock,
    filing_drift_fast,
    idx_ban,
    lean_okx,
    pump_echo,
    reopen_fade,
    shared_coins,
)
from lemma.forwardtest.round19 import run

CRYPTO: tuple[Any, ...] = (reopen_fade, lean_okx, coin_ban, calm_bulls, shared_coins)
STOCKS: dict[str, tuple[Any, ...]] = {"idx": (idx_ban,), "us": (auction_clock, crowd_clock, pump_echo, filing_drift_fast)}
LOCAL = {"tw-sales-publication"}  # on Rassam's Mac only (D-242): it reads Anue's notices, and its files are not in the public repo
if find_spec("lemma.forwardtest.tw_publication"):
    STOCKS["us"] += (import_module("lemma.forwardtest.tw_publication"),)


def tick() -> None:
    run((*CRYPTO, *STOCKS["idx"], *STOCKS["us"]))


def status(market: str) -> list[dict[str, Any]]:
    """Every book of this market, WIN first. The US books run under the crypto bot's Play, as in rounds 19 and 20."""
    got = [m.status() for m in (STOCKS["idx"] if market == "idx" else (*CRYPTO, *STOCKS["us"]))]
    flat = [s for one in got for s in (one if isinstance(one, list) else [one])]  # a module with two accounts gives a list
    return sorted(flat, key=lambda s: s["tier"] != "WIN")

"""The strategies that survived round 19, each on its own paper account (scripts/research/round19/STATE.md).

They run on one thread of their own: a Jakarta or New York book downloads for a minute or two after its close, and the
15-second bots must not wait for that. Every `tick` checks Play, the lid and its own clock, and returns at once when nothing is due.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from typing import Any

from edgewise.forwardtest import (
    bounce_short,
    cascade_rebound,
    coin_rotation,
    flow_machine,
    flow_v2,
    hlp_vault,
    idx_events,
    idx_leaders,
    idx_neural,
    idx_trend_state,
    insider_score,
    listing_short,
    lockup_fade,
    ml_crypto,
    unlock_short,
    us_discount,
    us_engine,
    venue_fade,
    vol_regime,
)

log = logging.getLogger(__name__)
EVERY = 30  # seconds between looks
CRYPTO = (flow_v2, flow_machine, listing_short, vol_regime, hlp_vault, venue_fade, cascade_rebound, coin_rotation, bounce_short,
          unlock_short, ml_crypto)  # last: its morning run takes a minute or two
STOCKS = {"idx": (idx_leaders, idx_neural, idx_trend_state, idx_events), "us": (us_engine, us_discount, lockup_fade, insider_score)}


def tick() -> None:
    for m in (*CRYPTO, *STOCKS["idx"], *STOCKS["us"]):
        try:
            m.tick()
        except Exception:  # one book must not stop the others
            log.exception("%s paper job failed", m.__name__)


def status(market: str) -> list[dict[str, Any]]:
    """Every book of this market, WIN first. The US books run under the crypto bot's Play, as LIT NQ does."""
    if market == "idx":
        got = [*idx_leaders.status(), *idx_neural.status(), idx_trend_state.status(idx_trend_state.TREND),
               idx_trend_state.status(idx_trend_state.RESCUE), idx_events.status()]
    else:
        got = [*us_engine.status(), us_discount.status(), lockup_fade.status(), insider_score.status()]
        for m in CRYPTO:
            one = m.status()  # a module with two accounts gives a list
            got += [{"venue": "crypto", "tier": "WIN"} | s for s in (one if isinstance(one, list) else [one])]
    return sorted(got, key=lambda s: s["tier"] != "WIN")


def start(wait: Callable[[float], None] = time.sleep) -> None:
    def loop() -> None:
        while True:
            tick()
            wait(EVERY)

    threading.Thread(target=loop, name="round19-books", daemon=True).start()

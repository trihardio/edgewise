"""Crash Net, average of 12, on paper: the Crash Net of round 20 with its versions in equal parts (round 22, lab paper_gap).

crash_net.py trades the one version that won the years before; both reviews found that the choice adds nothing. This account trades twelve
versions at once: out after 1, 4, 12 or 24 hours, on the 20, 40 or 100 most traded coins. The rule is the reviewer's rebuild,
`scripts/research/round22/review_paper_gap/cn_sim.py` (TWELVE), copied and not changed (tests/test_crash_net_all.py plays its trades again
on the same bars). The daily list, the orders written a bar ahead, the honest fills, the costs and the money code are crash_net.py's.
- Each version has 1 / (its coins x 4 depths) of its part in every order, so all orders together are 1x.
- A lot is one coin, depth and length of holding; `tops` names the lists it belongs to, because a version that holds the coin already sits out.
- Out: a resting sell that takes back 80% of the drop, or at market so many hours after the bar that filled it.

Why 12 and not all 384: the review gives them the same result (29.2% a year, Sharpe 2.60, worst fall 5.4%, against 28.8%, 2.65 and 4.9%) from the
same coins and requests, and half of the 384 must sell in the first seconds of the next bar when fewer than six coins fall. The
bot's loop, which many accounts share, cannot promise that.

Never more than 1x. On 10 October 2025 these twelve stood 53.6% down inside the day with 98% of the money in, and ended it 3.8% down; at 2x
that is a wiped-out account. Its own 100,000 USDT account in `crash_net_all.json`, under the crypto bot's lock; nothing reaches an exchange.
It is the same bet as crash_net.py, so the two do not spread the risk.
"""

from __future__ import annotations

import json
import sys
from typing import Any

from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn

RULE, FILE = "crypto-crash-net-all", "crash_net_all.json"
CONFIG = json.loads((bot.ROOT / "config/round22/crash_net_all.json").read_text(encoding="utf-8"))
DEPTHS, HOURS, TOPS = CONFIG["depths"], CONFIG["hours"], CONFIG["tops"]
LEAST = 60           # coins with $2m a day the list must have: its last places may stay empty, a list this short is a broken answer
HALT = 67.0          # percent under the peak: 1.25 x the 53.6% inside 10 October 2025. The 5.4% of its midnight marks hides that fall: a stop
                     # at 15% would have sold near the bottom of it, and of 19 May 2021, a day that ended up 11.5%; frozen 2026-12-25
TESTED = {"sharpe": 2.66, "year_pct": 27.9, "max_drawdown_pct": 5.6, "worst_inside_day_pct": 53.6, "window": "2021-01 to 2026-11"}


def pick(bar: int) -> dict[str, Any]:
    """No yearly choice."""
    return {"depths": DEPTHS, "top": max(TOPS), "min_coins": 0}


def choose(day: int) -> dict[str, float]:
    return cn.choose(day, max(TOPS), LEAST)


def nets(L: dict[str, Any], bars: dict[str, dict[int, tuple[float, ...]]], x: int) -> list[dict[str, Any]]:
    """crash_net's buys, each with the coin's place in the list of its day and what all versions together want of it."""
    rank = {s: i for i, s in enumerate(L["list"]["v"], 1)}
    want = {s: round(len(HOURS) * units([t for t in TOPS if i <= t]), 4) for s, i in rank.items()}
    return [o | {"rank": rank[o["sym"]], "units": want[o["sym"]]} for o in cn.nets(L, bars, x, DEPTHS)]


def units(tops: list[int]) -> float:
    """What these lists want for one length of holding, in the bar's order size (the account / 100 coins / 4 depths)."""
    return sum(max(TOPS) / t for t in tops) / len(TOPS) / len(HOURS)


def split(o: dict[str, Any], lots: list[dict[str, Any]], x: int) -> list[dict[str, Any]]:
    """One lot for each length of holding, for the lists that have the coin and do not hold this depth of it yet."""
    out = []
    for h in HOURS:
        busy = {t for p in lots if (p["sym"], p["m"], p["hours"]) == (o["sym"], o["m"], h) for t in p["tops"]}
        if tops := [t for t in TOPS if o["rank"] <= t and t not in busy]:
            out.append({"units": units(tops), "hold": h * cn.HOUR // cn.BAR + 1, "hours": h, "tops": tops})
    return out


def tick(now: float | None = None) -> None:
    cn.tick(now, sys.modules[__name__])


def status() -> dict[str, Any]:
    return cn.status(sys.modules[__name__])

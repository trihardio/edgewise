"""Venue Fade, average of 128, on paper: the New-Venue Fade of round 19 with all its versions in equal parts (round 22, lab paper_gap).

venue_fade.py trades the one version that won the years before, which is close to a coin toss. This account trades every version at once;
the rule is the reviewer's rebuild, `scripts/research/round22/review_paper_gap/vf_sim.py`, copied and not changed
(tests/test_venue_fade_all.py plays a month of its coins again on the same bars). The coins, the look at 23:50 UTC, the sale at
00:00:05, the hedge basket, the costs and the money code are venue_fade.py's.
- 128 versions (`config/round22/venue_fade_all.json`): four lists of venues, out after 3, 7, 14 or 30 days, with or without the hedge, with
  or without a stop 30% above the entry, and every coin or only those up more than 10% in the last 72 hours.
- Each version sells 10% of its own part a coin, at most ten coins at once, one position a coin. In sum an Upbit or Bithumb coin gets
  7.5% of the account (half of that if it did not jump), a Coinbase coin a third of it; half is hedged, half has the stop, and a quarter is
  bought back after each of the four periods.

A coin is held as two shorts, one with the stop and one without. Each has a `leg` for every period with the versions in it (`who`), because
a version whose ten places are full, or that holds the coin already, sits out. A short keeps its units until it is bought back; one without
the stop has no limit to its loss (QUSDT rose to 10.6 times its entry in October 2026).
Its own 100,000 USDT account in `venue_fade_all.json`, under the crypto bot's lock; nothing reaches an exchange. It is the same bet
as venue_fade.py, so the two do not spread the risk.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from typing import Any

from lemma.forwardtest import bot
from lemma.forwardtest import listing_short as ls
from lemma.forwardtest import venue_fade as vf

RULE, FILE, TIER = "crypto-venue-fade-all", "venue_fade_all.json", "WIN"
CONFIG = json.loads((bot.ROOT / "config/round22/venue_fade_all.json").read_text(encoding="utf-8"))
VOTES = list(product(CONFIG["venues"], (False, True), (False, True)))  # (venues, hedged, only coins that jumped): `who` counts in these
NEVER = 99.0         # the stop of the versions without one: a hundred times the entry
STOPS = (CONFIG["stop"], NEVER)
VERSIONS = len(VOTES) * len(CONFIG["holds"]) * len(STOPS)
HALT = 15.0          # 1.25 x the worst fall of 9.5% is less than the 15% every account gets; frozen 2026-12-25
# The review says 16.9%, 1.54 and 9.4%. That is the mean of 128 pots that are filled up again every night, and 10.7% of it is one day on which four
# nearly empty pots tripled (27 October 2026). These are his own trades, costs and 00:01 fills counted in one account, as it runs here
# (`wire_venue_fade_all.py years`).
TESTED = {"sharpe": 1.55, "year_pct": 15.0, "max_drawdown_pct": 9.5, "window": "2022-01 to 2026-11"}


def pick(now: float) -> dict[str, Any]:
    """No yearly choice: some version trades each of the venues."""
    return {"venues": list(vf.WAIT)}


def lots(L: dict[str, Any], e: dict[str, Any], dollars: float, today: int) -> list[dict[str, Any]] | str:
    """The shorts for one coin: the part of every version that wants it and has a place left."""
    out = []
    for d in STOPS:
        legs = []
        for hold in CONFIG["holds"]:
            held = [(p["sym"], g["who"]) for p in L["shorts"] if p["d"] == d for g in p["legs"] if g["hold"] == hold]
            who = [i for i, (venues, _, jumped) in enumerate(VOTES)
                   if e["venue"] in venues and (e["jump"] > CONFIG["jump"] or not jumped)
                   and not any(s == e["sym"] and i in w for s, w in held) and sum(i in w for _, w in held) < vf.SLOTS]
            if who:
                legs.append({"hold": hold, "until": today + hold, "who": who})
        if legs:
            size, hedge = (dollars * n / VERSIONS for n in parts(legs))
            out.append({"size": size, "hedge": hedge, "d": d, "until": legs[0]["until"], "legs": legs})
    return out or f"every version already holds {e['sym']} or has ten shorts open"


def parts(legs: list[dict[str, Any]]) -> tuple[int, int]:
    """(versions, hedged versions)"""
    who = [i for g in legs for i in g["who"]]
    return len(who), sum(VOTES[i][1] for i in who)


def keeps(L: dict[str, Any], p: dict[str, Any], px: dict[str, float], at: float, today: int) -> bool:
    """Buy back the legs whose time is up, with their share of the hedge. False when no leg is left: the caller closes the short."""
    rest = [g for g in p["legs"] if g["until"] > today]
    if not rest:
        return False
    (n, hedged), (n_rest, hedged_rest) = parts(p["legs"]), parts(rest)
    price, before, stay = px.get(p["sym"], p["price"]), p["cost"], hedged_rest / hedged if hedged else 0.0
    ls.cover(p, price, p["left"] * (1 - n_rest / n), at, "time")
    L["cost"] += p["cost"] - before
    ls.mark(L, p, price)
    p["hedge_pnl"] = p.get("hedge_pnl", 0.0) + sum(q * (1 - stay) * (px.get(s, e) - e) for s, (q, e) in p["hedge"].items())
    p["hedge"] = {s: [q * stay, e] for s, (q, e) in p["hedge"].items() if stay}
    p["legs"], p["until"] = rest, rest[0]["until"]
    return True


def tick(now: float | None = None) -> None:
    vf.tick(now, sys.modules[__name__])


def status() -> dict[str, Any]:
    """venue_fade.status; the shorts without a stop show none."""
    s = vf.status(sys.modules[__name__])
    for p in s["positions"]:
        if p.get("stop", 0.0) > 50 * p.get("entry", 1.0):
            p["stop"] = None
    for t in s["trades"]:
        if t["stop_pct"] == 100 * NEVER:
            t["stop_pct"] = t["r"] = None
    return s

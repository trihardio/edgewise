"""Weekend Snapback, new exits, on paper (round 22, lab wildcard): the account of `weekend_snapback.py` with other hours to sell.

Everything but the hours is the old account's own code: the same names, the same entries, the same costs. The old one sells a third each
on Sunday 23:00, Monday 09:00 and Monday 14:00 UTC. This one sells when the shares themselves trade again: Monday 02:00, 03:00 and 04:00.
The rule picks the best three of eleven hours by the Sharpe of all earlier weekends. It has picked these three every weekend since July
2026, so they stand here as they are; `scripts/research/round22/wire_weekend_snapback.py` picks again.

The reviewer: the gain over the old hours is not proven (t 0.3), and all of it is nine months of one year. So it stays small: never more
than 100,000 dollars at work, $10,000 a name, the most this market can take, however much it has made. On Saturday 14 November 2026 the
test lost 6.1% in a day, 95 of its 100 trades long and most of them tied to bitcoin. Same entries as the old account: count them as one bet.
"""

from __future__ import annotations

from typing import Any

from lemma.forwardtest import weekend_snapback as ws

BOOK = ws.Book(rule="crypto-weekend-snapback-exits", file="weekend_snapback_exits.json", look=ws.look,
               exits=(50, 51, 52),  # hours after Saturday 00:00 UTC
               most=100_000.0,
               halt=15.0,           # percent under the peak: 1.25 x the reviewer's worst fall of 7.1% is under the least we use
               tested={"sharpe": 2.52, "year_pct": 52.0, "max_drawdown_pct": 7.1,
                       "window": "2026-03-28 to 2026-12-21: +36.1% in nine months, stretched to a year"})


def tick(now: float | None = None) -> None:
    ws.tick(now, BOOK)


def status() -> dict[str, Any]:
    return ws.status(BOOK)

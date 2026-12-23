"""Prize Fade on paper: short a young coin when a trading prize on it starts or ends, long BTC and ETH against it (round 20, lab wildcard).

MOONSHOT, watched and not to be funded: nearly all of its record comes from 2025 (+169%). It lost about 15% in 2026 and 16% in the last 12
months, and without 2025 it made 3.7% a year.

The rule is the reviewer's rebuild, `scripts/research/round20/review_wildcard/` (prize_book.py, prize_cmp.py), copied and not changed
(tests/test_prize_fade.py plays its trades again on the same bars). The account, its costs and its hours are those of upgrade_fade.py:
- Events: the start and the end of tournaments, trading competitions, voucher pools, quizzes and the like on one to three coins, from Binance's
  notice texts and Bybit's announcement list, read by the reviewer's and the lab's parser (event_notices.py).
- One event a coin in 48 hours, counted among starts, among ends, and among both for the settings that use both.
- `config/round20/event_fades.json` holds the five settings of each year (start, end or both; the coin's greatest age in days; hours; hedge; size).
  A setting puts 15% of its part on an event, or 15% x 6% / the coin's daily volatility, 20% at most, and is never more than 100% short.

What the live account does otherwise: a prize start counts from its notice. About 180 of the 597 starts in the lab's list lay before their
notice was out, which nobody could have traded; with those moved to the notice the reviewer's engine makes 28.6% a year, Sharpe 1.27, worst
fall 24.5% (31.8%, 1.35 and 21.4% as reviewed). Bybit's own dates are often midnight of the day, so such a start is entered up to 6 hours
after that and counted as missed when we read of it later. In 2026 no chosen setting uses starts, in 2027 one of five does.
Its own 100,000 USDT account in `prize_fade.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

from typing import Any

from lemma.forwardtest import upgrade_fade as uf

PRIZE = uf.Fade("crypto-prize-fade", "prize_fade.json", "prize", 0.15, 0.2, 27.0,  # 1.25 x the review's worst fall of 21.4%; frozen 2026-12-24
                lambda s, f: s[0] in f["first"] and f["age"] < s[1], lambda kind: (kind, "both"))
RULE, FILE, HALT = PRIZE.rule, PRIZE.file, PRIZE.halt
# The reviewer had 31.8% a year, Sharpe 1.35, fall 21.4%, but 183 of 597 tested starts were at another hour, most before the notice.
# These are his engine's figures with every start counted from the notice (WIRING_NOTES.md, 2026-12-24).
TESTED = {"sharpe": 1.27, "year_pct": 28.6, "max_drawdown_pct": 24.5, "year_2026_pct": -14.7, "last_12_months_pct": -16.0, "window": "2023-01 to 2026-12-21"}
NOTE = "Being watched, not to be funded: 2025 made nearly all of its record. It lost about 15% in 2026 and 16% in the last 12 months."


def tick(now: float | None = None) -> None:
    uf.tick(now, PRIZE)


def status() -> dict[str, Any]:
    return uf.status(PRIZE, TESTED, "MOONSHOT") | {"note": NOTE}

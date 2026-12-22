---
type: strategy
status: forward-testing
market: crypto
kind: swing
symbols: [The 80 most traded Binance USDT perps, chosen each day]
timeframe: 1d
yaml: null
tags: [strategy, crypto, long-short, market-neutral, taker-flow, funding]
source: claude
updated: 2026-12-22
---
# Crypto Flow Book

Built 2026-12-22 in round 17. A hedged portfolio, not a chart setup: about 75 small positions, half long and half short,
rebalanced once a day. It has no YAML because the strategy DSL trades one coin at a time. Code:
`src/edgewise/forwardtest/flow_book.py` (paper), `scripts/research/round17/` (research).

## Hypothesis
Two facts about a coin predict its next one to two weeks, in return and not only in rank:
- **Taker flow.** Buyers who pay the spread for a week are in a hurry, and large orders are split over days. The buying
  tends to go on.
- **Funding.** When longs pay high funding, the crowd is already in with borrowed money. They pay the short every eight
  hours and have to sell when the move stalls.

The losing side is the late, leveraged buyer of a popular coin.

## Rules (closed UTC days, trade at 00:00 UTC)
- Universe: Binance USDT perps, 30+ days old, 30-day median volume of at least $2M a day. Two lists: the top 40 and top 80.
- Score: percentile rank of the 7-day mean taker-buy share, minus the percentile rank of the 3-day mean daily funding.
- Long the top fifth, short the bottom fifth. Each side is half the book; inside a side, size is 1 / 30-day volatility.
- Held 7 and 14 days in overlapping daily tranches. The strategy is the average of the four books (2 lists x 2 holds).
- No leverage beyond 1x gross. No stop on a single coin: the hedge and the size are the risk control.
- The paper account closes everything and stops at a 15% drawdown (`config/risk.yaml`, `drawdown_halt_pct`).

## Evidence
Costs in every figure: taker 0.05% a side, slippage 2 bps (majors) or 10 bps (the rest), real funding.

| | Design 2020-09 to 2023-12 | Sealed 2024-01 to 2026-11, read once |
|---|---|---|
| Sharpe | 1.88 | 1.67 |
| Return a year (simple) | +32.7% | +29.2% |
| Max drawdown | 14.0% | 11.3% |
| Months up | 68% | 66% |
| Return a year at 2x costs | +26.8% | +22.9% |

- By year: +27 (Sep-Dec 2020), +59, +14, +8, then +33.9, +33.4, +18.0 (to November 2026).
- A blind rebuild from the raw hourly bars gave Sharpe 1.88 and 1.72, daily correlation 0.994, no lookahead.
- Trading 1, 4 or 12 hours late keeps it (Sharpe 1.55 to 1.70 after 2024).
- Monte Carlo 95th-percentile drawdown: about 25%.
- December 1-20, 2026, bars no backtest here had read: **-2.29%**, while Bitcoin fell 22%.

## The case against
- **It leans against altcoins.** After 2024 it made -0.09% a month in the 14 months alts rose and +4.12% in the 21 they
  fell. Alpha after the lean is still +24% a year (t 2.9). Expect it to go quiet in an alt rally.
- **A few coins carry it.** Without its ten best coins, picked in hindsight, Sharpe after 2024 falls to 0.79.
- **It is sensitive to slippage.** Sharpe after 2024 is 1.30 at 30 bps a side on alts and 0.86 at 50.
- **The sealed years were not fully unread:** round 10 had tested a weekly funding tilt up to 2024-06 (and failed it).
- The probability that it is not luck (deflated Sharpe) is 0.956 at 54 trials and 0.89 at a guessed 300.
- For real money it needs about 63 orders a day, and `config/risk.yaml` caps altcoins at 15% of the portfolio, which this
  book exceeds.

## Measured on the way (round 17 edge map, 2020-23)
Volatility, the largest one-day jump and short-term momentum rank future returns strongly (rank correlation -0.11 to
-0.16 in the top 40) but the mean return spread is about zero. Shorting them wins often and pays nothing, because one
coin that multiplies takes it back. That is why many confluences raise the win rate and not the return.

## Related
[[Crypto Listing Decay Short]] · [[Crypto Forced-Flow Book]] · [[Crypto research ledger]]

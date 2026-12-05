---
type: strategy
status: rejected
market: crypto
kind: intraday
symbols: [Binance coin perpetuals]
timeframe: 1h
yaml: strategies/crypto-sweep-reclaim-flow.yaml
tags: [strategy, crypto, intraday, order-flow, mean-reversion]
source: claude
updated: 2026-11-29
---
# Crypto Sweep Reclaim Flow

Built in [[2026-11-29 Crypto strategies round 3, managed exits]]. **Rejected: F on its one holdout look.**

## Hypothesis
A break of the 48-hour low sets off stops and liquidations. A close back above it on unusually strong market buying says
the selling was forced, so price recovers over 1-2 days. `taker()` needs Binance perpetual candles.

## Rules
Long only, 1h: low under the prior 48-bar low, close back above it and in the top 40% of the bar,
`zscore(taker(4), 168) > 0.5`, ATR above 2.5% of price, 1 of 4 confluences. Stop 4 ATR, target 3R, out after 48 bars. Half
off at 1R, then break-even; early exit on RSI(14) above 75.

## Results
| Set | Trades a year | Win rate | R | At 2x costs | Demo | Grade |
|---|---|---|---|---|---|---|
| Design, 2020-2024 | 288 | 60.2% | +0.180 | +0.156 | +43.7% | C |
| **Holdout, 2025-01 to 2026-10** | 236 | 51.5% | **+0.017** | -0.010 | **-18.6%** | **F** |

## Lesson
The raw signal's 24-hour move shrank every year from 2021: +3.25%, +0.94%, +0.59%, +0.30% in 2024, about its cost. Positive
halves hid that: a year-by-year decline is a warning even when both halves pass. Stops under 4 ATR sell the second dip.

## Changelog
- v1 (2026-11-29): chosen from the design versions counted in the research note; one look, then rejected.

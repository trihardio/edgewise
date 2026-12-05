---
type: strategy
status: rejected
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 1d
yaml: strategies/crypto-trend-donchian-v4.yaml
tags: [strategy, trend, crypto, funding, rejected]
source: claude
updated: 2026-11-28
---
# Crypto Trend Donchian v4 (funding filter)

Built 2026-11-28 in [[2026-11-28 Crypto strategies round 2, survivorship-free]] as idea C3 of
[[2026-11-28 New strategy research]]: [[Crypto Trend Donchian v2]] plus one rule. **Rejected** on its one holdout look.

## Hypothesis
High perp funding means crowded leveraged longs; high carry predicts crashes (Schmeling, Schrimpf and Todorov,
"Crypto carry", BIS Working Paper 1087). Rule fixed in advance: skip the entry when the coin's 7-day mean funding
(`funding(7)`, new DSL function) ranks above 90 against its own last 180 days (`pct_rank`). No perp history: no filter.

## Data
Funding settlements of 336 Binance USDT-M perps (delisted included) from the public archive
(`data/futures/um/monthly/fundingRate`, starts 2020-01; 2019-09 to 2019-12 is not in it) plus the public REST for
November 2026. Mean BTC funding 2020-2026: 0.0106% per 8h, the engine's flat 0.01% charge.

## Result
| Set | Trades | Per year | Win % | Exp R | PF | Demo | Demo DD | Grade |
|---|---|---|---|---|---|---|---|---|
| Design (seen) | 351 | 39.4 | 39.0 | +0.68 | 2.48 | +251% | -13.9% | (seen) |
| Clean holdout | 353 | 38.0 | 26.6 | +0.32 | 1.61 | +96% | -32.4% | D (50.2) |
| v2 on the same holdout | 399 | 43.0 | 29.8 | +0.32 | 1.62 | +117% | -25.8% | D (51.1) |

The filter removed about 12% of trades and changed nothing that matters: same expectancy, lower demo return, deeper
drawdown. 99.4% of its trades sit inside a v2 trade. Funding is high in every strong run, so the filter cannot tell a
crowded top from a healthy trend at this horizon.

## Changes
- 2026-11-28: created and set to `status: rejected` (clean holdout D, no gain over v2).

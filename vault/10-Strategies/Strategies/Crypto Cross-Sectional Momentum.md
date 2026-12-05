---
type: strategy
status: rejected
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 1d
yaml: strategies/crypto-xs-momentum.yaml
tags: [strategy, momentum, cross-sectional, crypto, rejected]
source: claude
updated: 2026-11-28
---
# Crypto Cross-Sectional Momentum

Built 2026-11-28 in [[2026-11-28 Crypto strategies round 2, survivorship-free]] as idea C1 of
[[2026-11-28 New strategy research]]. **Rejected** on its one holdout look (grade F).

## Hypothesis and sources
Among liquid coins, the last 2-4 weeks' winners keep outperforming for 2-4 weeks (Liu, Tsyvinski and Wu, Journal of
Finance 2022; Dobrynskaya 2023). Against: Grobys and Sapkota 2019 (no momentum payoff, monthly).

## Rules (one pre-declared variant)
Each Sunday daily close: rank the coins by 14-day return with the new DSL function `xrank("roc(close, 14)")` (peers =
today's top 40 live; the point-in-time top 40 in research); buy a top-5 coin that closes above its 100-day EMA while
BTC is above its 200-day SMA, with 2 of 3 confluences (RVOL(20) > 1.2, ADX(14) > 20, efficiency(20) > 0.3). Exit at a
Sunday close when it falls out of the top 10, on a 3 ATR stop, or after 28 days.

## Result
| Set | Trades | Per year | Win % | Exp R | PF | Demo | Demo DD | Grade |
|---|---|---|---|---|---|---|---|---|
| Design (seen) | 183 | 20.6 | 43.2 | +0.19 | 1.53 | +39% | -10.9% | (seen) |
| Clean holdout | 198 | 21.3 | 36.4 | +0.05 | 1.13 | +7% | -19.2% | F (29.1) |
| Point-in-time top 40 | 381 | 41.1 | 39.6 | +0.12 | 1.31 | +28% | -19.4% | D (49.2) |

Weekly turnover at about 0.4% a round trip eats most of a weekly-horizon edge; 2x costs leave +0.02R on the holdout.
77.7% of its trades start inside a Donchian v2 trade: the leaders by 14-day return are the coins already breaking out.

## Changes
- 2026-11-28: created and set to `status: rejected` (clean holdout F).

---
type: strategy
status: rejected
market: crypto
kind: intraday
symbols: [Binance coin perpetuals]
timeframe: 1h
yaml: strategies/crypto-market-flush-rebound.yaml
tags: [strategy, crypto, intraday, liquidation, btc-filter]
source: claude
updated: 2026-11-29
---
# Crypto Market Flush Rebound

Built in [[2026-11-29 Crypto strategies round 3, managed exits]]. **Rejected: F on its one holdout look.**

## Hypothesis
When a coin and BTC both fall far outside their normal 4-hour range, much of the selling is forced, so it rebounds.

## Rules
Long only, 1h: the 4-hour move z-score under -2 for the coin and BTC, ATR above 1.5% of price, and all three of: BTC down
3% in 24h, 07-21 UTC, the coin above its 200-bar EMA. Stop 4 ATR, target 3R, out after 48 bars. 30% off at 1.5R; SL+ to
+0.25R after 1.5R and +1.5R after 3R.

## Results
| Set | Trades a year | Win rate | R | At 2x costs | Demo | Grade |
|---|---|---|---|---|---|---|
| Design, 2020-2024 | 194 | 59.9% | +0.274 | +0.245 | +42.0% | C |
| **Holdout, 2025-01 to 2026-10** | 52 | 36.8% | **-0.224** | -0.265 | **-3.6%** | **F** |

## Lesson
The design halves were +0.355R and +0.064R: most of the result was before 2023. Requiring all three confluences picked
a small set of trades that did not repeat. It made -0.49R in 2025 and +0.21R in 2026, on 59 and 36 trades.

## Changelog
- v1 (2026-11-29): one look, then rejected.

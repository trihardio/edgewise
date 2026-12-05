---
type: strategy
status: rejected
market: crypto
kind: intraday
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 4h
yaml: strategies/crypto-intraday-trend-pullback.yaml
tags: [strategy, trend, pullback, crypto, intraday, rejected]
source: claude
updated: 2026-11-28
---
# Crypto Intraday Trend Pullback

Built 2026-11-28 in [[2026-11-28 Crypto intraday, one more try]] as its one pre-declared candidate. **Rejected** on
its design set and its one holdout look.

## Hypothesis
Every frequent 15m-4h crypto idea lost after about 0.4% round-trip costs ([[2026-11-28 Crypto strategy lab]]). The
only measured edge is the daily long trend ([[Crypto Trend Donchian v3]]). So time a 4h entry inside that trend: buy
the end of a 4h pullback while the coin is in a fresh 20-day breakout and BTC is above its 200-day, target 3 times
the stop (at least +3% net), out within 2 days.

## Rules (4h bars; signal on the close, fill at the next open)
- Regime: a 4h close above the prior 20-day high in the last 10 days; close above the prior 10-day low and the 50-day
  EMA; BTC above its 200-day average (all on 4h bars: 120, 60, 300 and 1200 bars).
- Trigger: the 4h close crosses back above the 4h EMA 20.
- The 3R target must be at least +3.4% gross. Confluences, 2 of 3: volume above its 20-bar average, a close in the top
  40% of the bar, BTC's 4h close above its 4h EMA 20.
- Stop 1.5 ATR(14), target 3R, time stop 12 bars (2 days).

## Result (round 2 harness, point-in-time top 40 with delisted coins, official engine and grade)
| Set | Trades | Per year | Win % | Exp R | PF | 2x cost R | Demo | Demo DD | +3% net | Grade |
|---|---|---|---|---|---|---|---|---|---|---|
| Design (seen, 2024-12 to 2026-11) | 527 | 267.7 | 29.8 | -0.28 | 0.55 | -0.39 | -32.0% | -33.5% | 16.3% | F |
| Clean holdout (2019-2026) | 3,467 | 373.7 | 38.7 | -0.06 | 0.88 | -0.15 | -59.7% | -67.4% | 26.2% | F |

Seven one-change variants (stop 1.0 or 2.0 ATR, target 2.5R, 6-bar hold, no confluences, a 6-bar-high trigger,
v3's 100-day EMA) all stayed between -0.23R and -0.35R on the design set. On the holdout it was about 0R even in
2020 (+0.01R) and 2021 (-0.01R), the years the daily trend paid. 46% of its holdout trades start inside a
Donchian v3 trade on the same coin, and those lose too (-0.05R).

Why it fails: half the trades hit the 1.5 ATR stop within 2 days, 5% reach 3R. The daily trend's gain comes from
the few coins that run for weeks; a 2-day slice of the trend carries about none of it.

## Changes
- 2026-11-28: created and set to `status: rejected` (design -0.28R, clean holdout F at -0.06R, demo -60%).

---
type: strategy
status: forward-testing
market: crypto
kind: swing
symbols: [BTC and ETH, plus the 10 and the 30 most traded Binance USDT perps]
timeframe: 1d
yaml: null
tags: [strategy, crypto, trend, long-flat, unpassed]
source: claude
updated: 2026-12-22
---
# Crypto Trend Majors

**Unpassed paper test** (Rassam's yes, 2026-12-22, D-217). It has design years only and no unseen test.

**Rule.** Once a day, hold major coins that have been rising and stay in cash when they have not. The signal is the mean sign of the
return over three lookbacks (7/14/28 and 28/60/120 days), on three coin lists, all six versions averaged. Sized to 20% yearly
volatility, at most 1x, never short. Code: `src/edgewise/forwardtest/trend_book.py`; frozen rule: `scripts/research/round18/sleeves/FREEZE_trend.md`.

**Why it is here.** The [[Crypto Flow Book]] earns about nothing extra when alts rise. In 2020-09 to 2023-12 this rule moved against it
(correlation -0.21), and the two at equal risk had Sharpe 2.20 against 1.66 alone, drawdown 6.4% against 10.0%.

**Alone, design years:** Sharpe 1.27, +13.6% a year, drawdown 13.4%, 2022 -9%.

**The case against.** The daily-trend family has read every year to 2026-11, and Donchian lost 0.192R a trade on 2025-01 to 2026-10.
Expect well under the design figures.

**Stops for good:** 15% below its peak, or at or below its start from paper day 180 on. **Judged once at 180 days** with the Flow Book.
**R a trade:** it has no stop per trade, so the 1R target does not apply to it. Results: [[2026-12-22 Strategies round 18]].

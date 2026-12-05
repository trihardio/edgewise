---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [All Binance perps, coins 10 to 24 days after their Binance spot listing]
timeframe: 1d
yaml: strategies/crypto-listing-decay-short.yaml
tags: [strategy, short, crypto, listing]
source: claude
updated: 2026-12-05
---
# Crypto Listing Decay Short

Built 2026-12-05 in crypto round 7 ([[2026-12-04 Crypto strategies round 7, new sources]], D-152). The only one of
five round 7 finalists that passed its holdout look. Forward test only.

## Hypothesis
In a coin's first weeks on Binance, airdrop and unlock supply comes to market while launch attention fades. A down day
in that window tends to keep going.

## Rules (signal on bar close, fill at next open)
- Short only, daily bars, a coin with a Binance perpetual.
- `listing_age()` from 10 to 24: days since the coin's first Binance spot daily bar. A trading halt or token swap does
  not restart the count.
- A down day: the close is under the prior close.
- Stop above the 5-day high, at least 5% away. Target 2R; half off at 1R and the stop to break-even; 60-day time stop.

## Evidence
| Sample | Trades | Avg R | Win % (break-even) | Demo account |
|---|---|---|---|---|
| Validation 2022-08 to 2024-06 | 120 | +0.246 | 63.3 (51.1) | +32.2% / -5.4% |
| Holdout 2024-07 to 2026-11, point-in-time top 250 | 239 | +0.201 (2x costs +0.156) | 61.5 (51.3) | +27.9% / -5.6% |
| All Binance perps, listings from 2024-07 (app batch, in-sample side) | 213 | +0.236 | 63.8 | |

Holdout by year: 2024 H2 +0.166R, 2025 +0.203R, 2026 +0.235R; 9 of 10 quarters positive. The average net move is about
+6% a trade, under the 10-15% swing target ([[trade-return-targets]]).

## The case against
- In the holdout, every short on a coin aged 10-24 days earned +0.129R. The down-day trigger added about +0.07R on
  top, within noise. Most of the edge is "new listings fall", which held over 2024-26 and can end when the listing
  market turns.
- It was the best of 237 short versions that survived training, a positive family. In the real engine its training
  result was only t 0.95.
- Funding on new perps can be extreme: the median is +0.015% received, but the mean is -2.1% of notional.
- The app's usual batch cannot grade it: a per-coin 70/30 split puts every listing trade in-sample. Its grade comes
  from a batch with out-of-sample = trades entered from 2024-07-01 (`edgewise batch … --oos-from 2024-07-01`).

## Live needs
`listing_age()` reads the coin's first Binance spot kline once a day (`api/v3/klines`, public). The scan reads coins
with as few as 6 daily bars for this strategy (`min_bars: 6`; the default is 60).

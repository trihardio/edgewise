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
updated: 2026-12-08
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

## Round 11 (2026-12-08, D-177): size, anatomy, and four hidden coins
From [[2026-12-08 Crypto strategies round 11]]. The rules are unchanged.
- **The demo's -5.6% is not the drawdown of taking every signal.** That demo skipped 80 of the 239 holdout trades
  under `risk.yaml`'s 5% open-risk limit and the crypto bucket, and booked equity only at exits. Every signal at 1% of
  equity, marked daily: +52.9% over 2024-07 to 2026-11 (+19.3% a year), drawdown -14.06%, up to 20 positions open
  together and 19.23% of equity at risk at once. The paper bot skips those limits (D-108), so this is its path.
- **1% a trade is the size the evidence supports, not more.** Rule fixed before any number: the largest size whose
  95th-percentile drawdown stays within 25% with the edge halved (block Monte Carlo by entry week). 1%: 23.6%. 1.5%:
  33.9%. The margin is thin: resampling only weeks that had entries gives 26.7% at 1%. Yearly at 1%: 2024 H2 +5.0%,
  2025 +38.2%, 2026 +5.4%.
- **No filter or exit improves it** (10 versions on the same listings: day-0 volume front-loading, airdrop or primary
  listings only, float, FDV, a funding guard, longer holds). Every one lowers total R a year.
- **Where the return comes from:** in 2024-07 to 2026-10 a short on a random day of the same young coins made +0.271R
  against the rule's +0.204R, so the down-day trigger added nothing there. The 2R target and the 60-day time stop
  carry the profit. Trades opened with BTC above its 200-day average did better (+0.24R and +0.27R against +0.15R and
  +0.10R); a split, not a rule.
- **Ticker renames count as listings.** About 14 of the 239 holdout trades are renames whose new spot pair starts the
  age count (RNDR to RENDER, MATIC to POL, BNX to FORM, STPT to AWE, ERN to EPIC, LIT to HEI). They earned +0.12R
  against +0.19R for the rest. Left in: they are part of the tested rule.
- **Funding in 2024-26:** shorts paid a mean 1.43% of notional, median 0%, 95th percentile 8.07%; the worst trade paid
  42.8%.
- **Fixed:** `listing_age()` never fired on 1000SATS, 1000CAT, 1000CHEEMS and 1MBABYDOGE, whose spot pairs carry the
  "1000" or "1M" prefix that the lookup stripped. The test traded them (7 of 239 holdout trades). The lookup now asks
  the perp's own name first.
- **No forward trade yet (2026-12-08).** Binance listed no spot coin between PREDICT (2026-10-29) and Monad
  (2026-12-02), so nothing has been 10 to 24 days old since 2026-12-05. MON is in the window 2026-12-12 to 2026-12-26.
- **The bot trades it smaller than tested:** it picks at most 60% of candidates and sizes 1.0, 0.6 or 0.3% by
  confluence and confidence. Taking every signal at a flat 1% is an open call on the [[Dev Board]].


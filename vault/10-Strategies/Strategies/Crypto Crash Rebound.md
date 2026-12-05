---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [Binance top 40 (batch)]
timeframe: 1d
yaml: strategies/crypto-crash-rebound.yaml
tags: [strategy, mean-reversion, crypto, liquidation]
source: claude
updated: 2026-11-28
---
# Crypto Crash Rebound

Built 2026-11-28 in the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]). Concepts: [[Mean Reversion Extremes]].

## Hypothesis
A coin down 20%+ in a week, far under its 20-day mean, is usually being sold by forced sellers (liquidated longs, stop
cascades). When that is done, price drifts back toward the mean within days. It is the only swing idea in the lab that
is not a trend trade.

## Rules (signal on bar close, fill at next open)
- Long: z-score(close, 20) < -2, close more than 20% under the close 7 days ago, close in the upper 60% of the day.
- At least 3 of 5 confluences: RVOL(20) > 1.5, BTC down 8%+ in the week, RSI(14) < 30, BTC above its 200-day SMA, lower
  wick at least 40% of the range.
- Exit: close at or above the 20-day SMA, or after 20 days. Stop 0.5 ATR under the signal day's low.

## Result (pooled batch, the official grade)
Job `bc100ac2f1e2`, Binance top 40, swing mode, daily bars from 2018-01-01, end 2026-11-27.

| Sample | Trades | Win % | Exp R | PF | Max DD (pooled 1% path) |
|---|---|---|---|---|---|
| In-sample | 184 | 63.0 | +0.26 | 1.96 | -7.3% |
| Out-of-sample | 39 | 51.3 | +0.12 | 1.34 | -6.2% |

2x costs +0.20R. Demo account **-3.2%**. 3/6 gates (trades, expectancy, OOS/IS ratio 0.48 fail). App grade **D** (45.0),
and carried by a few coins (coin bootstrap p05 -0.12R). Report: [[2026-11-27 Crypto Crash Rebound BINANCE Binance top 40 swing]].

## Lesson
Too rare: weekly 20% crashes inside a BTC bull market are a handful of days a year, and the OOS months held fewer than
the in-sample ones. The in-sample edge (+0.26R) halved out of sample.

## Changelog
- v1 (2026-11-28): two in-sample tries (a -15% weekly trigger added trades but cut the in-sample demo return from +13% to
  +2%, so -20% stayed). One OOS look; one left, not used: no in-sample reason for a change yet.

## Round 2 (2026-11-28, survivorship-free)
- clean holdout 277 trades (30 a year), +0.25R, PF 1.91, win 66%, demo +31% (DD -17%), grade C; robust when coins are resampled (+0.16R at the 5th percentile); 0.9% overlap with the trend set. A forward-test candidate, small return. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].

## R:R check in the Screener (2026-11-29, D-110)
- Job `bc100ac2f1e2` (39 trades): 14 reached 1R, 7 reached 2R and 2 reached 3R. Fewer than 10 trades reached 2R or 3R, so
  the Screener judges this strategy at 1R and caps its rows at D.
- This check did not use the 277-trade round 2 holdout (grade C) above, so it says little about that larger sample.
  Open item on the [[Dev Board]].

## v2: partial take-profit and SL+ (2026-11-29, [[2026-11-29 Crypto strategies round 3, managed exits]])
v2 (`strategies/crypto-crash-rebound-v2.yaml`) is live and v1 is `retired`: 30% off at 1.5R; SL+ to +0.25R after 1.5R and
+1.5R after 3R. Holdout (277 trades, 30 a year): v2 +0.237R, 65.7% wins, demo +28.6%, C; v1 +0.252R, 65.7%, demo +31.1%, C.
The app's top-40 batch (39 trades, months v2 was chosen on): v2 +0.268R, C; v1 +0.124R, D. The exits did not help on
unseen data; v2 is live because Rassam asked for managed exits and they cost 2.6 points of demo return.

## Round 6: no better version, and v2 fails on the coins it trades (2026-12-04, [[2026-12-04 Crypto strategies round 6, brute force]])
About 246,000 versions were designed on data before 2024-07. Two finalists failed the 2024-07 to 2026-11 holdout
(+0.050R and +0.008R, demo -14.8% and -24.5%). v2 unchanged on the point-in-time top 250 made +0.29R pooled but lost
20.9% on the demo account. Its gains sit on a few days when many coins crash at once, and the demo account can take only
a few of those signals; its average entry day loses (t -2.05). On All Binance perps v2 grades F (+0.014R, PF 1.03,
drawdown 39.8%). Its C comes from today's top 40. Shorts (blow-off fades) failed again. D-150.

**Paused 2026-12-04 at Rassam's ask (D-150):** `status: retired`. The scan shows its setups watch-only and the
forward bot no longer takes them. To restart, set the status back to `backtesting`.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/crypto-crash-rebound-v2.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[RSI]]

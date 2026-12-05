---
type: strategy
status: rejected
market: crypto
kind: swing
symbols: [Binance top 40 (batch)]
timeframe: 1d
yaml: strategies/crypto-trend-pullback.yaml
tags: [strategy, trend, pullback, crypto, btc-filter]
source: claude
updated: 2026-11-28
---
# Crypto Trend Pullback

Built 2026-11-28 in the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]). Same trend premise as
[[Crypto Trend Donchian v2]], different entry.

## Hypothesis
After a fresh 20-day breakout, the first dip to the 10-day EMA that turns back up is a second, cheaper entry into the
same trend: the stop sits under the dip instead of 3 ATR under a breakout close.

## Rules (signal on bar close, fill at next open)
- Long: a close above the prior 20-day high in the last 10 days; a low touched the 10-day EMA in the last 3 days; today
  closes above yesterday's high; close above the 100-day EMA; BTC above its 200-day SMA (`btc()`).
- At least 3 of 5 confluences: RVOL(20) > 1.2, close in the top 40% of the bar, ADX(14) > 25, BTC up over 20 days,
  efficiency(20) > 0.3.
- Exit: close below the prior 10-day low, or after 60 days. Stop 0.5 ATR(14) under the 5-day low. Long only.

## Result (pooled batch, the official grade)
Job `c494bdadf7d1`, Binance top 40, swing mode, daily bars from 2018-01-01, end 2026-11-27, costs as in the batch.

| Sample | Trades | Win % | Exp R | PF | Max DD (pooled 1% path) |
|---|---|---|---|---|---|
| In-sample | 387 | 37.5 | +0.75 | 2.66 | -12.6% |
| Out-of-sample | 152 | 35.5 | +0.74 | 2.71 | -20.4% |

2x costs: +0.66R. Demo account: **+67.4%**, max DD -10.0%. Average win +60.0% net. 6/6 gates. App grade **A** (84.9).
Report: [[2026-11-27 Crypto Trend Pullback BINANCE Binance top 40 swing]].

## Read this before trusting it
- 90% of its in-sample trades sit inside a Donchian v2 trade on the same coin: one bet, not two.
- Without its best 5 OOS trades (ZEC +47R, XLM, DOGE, INIT, HBAR) the OOS expectancy is +0.03R. Without ZEC, XLM, XRP
  and HBAR: +0.25R, PF 1.56. Survivorship of today's coin list helps it.

## Changelog
- v1 (2026-11-28): one in-sample design, one OOS look.

## Round 2 (2026-11-28, survivorship-free)
- clean holdout 400 trades, -0.00R, PF 1.00, demo +13%, grade F; 86% of its trades start inside a Donchian v2 trade. Rejection recommended to the lead (file not changed). Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].

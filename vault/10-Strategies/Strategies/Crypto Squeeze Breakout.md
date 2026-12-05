---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [Binance top 40 (batch)]
timeframe: 1d
yaml: strategies/crypto-squeeze-breakout.yaml
tags: [strategy, volatility, breakout, crypto, btc-filter]
source: claude
updated: 2026-11-28
---
# Crypto Squeeze Breakout

Built 2026-11-28 in the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]). Daily-bar successor idea to the failed
BTC Vol Squeeze Breakout (`strategies/btc-vol-squeeze-breakout.yaml`, 1h, BTC only; it has no vault note yet).

## Hypothesis
Crypto volatility clusters. A quiet spell (Bollinger Bands inside the Keltner Channel) is followed by a volatile leg; the
first close beyond the 20-day range after it picks the direction. Long only, and only in a BTC bull market.

## Rules (signal on bar close, fill at next open)
- Long: the squeeze was on in at least one of the 10 days before today; close above the prior 20-day high; BTC above its
  200-day SMA (`btc()`).
- At least 3 of 5 confluences: RVOL(20) > 1.5, close in the top 40% of the bar, close above the 100-day EMA, Bollinger
  width rising, BTC up over 20 days.
- Exit: close below the prior 10-day low, or after 60 days. Stop 2.5 ATR(14). No target. Long only.

## Result (pooled batch, the official grade)
Job `e3180554c0c6`, Binance top 40, swing mode, daily bars from 2018-01-01, end 2026-11-27.

| Sample | Trades | Win % | Exp R | PF | Max DD (pooled 1% path) |
|---|---|---|---|---|---|
| In-sample | 307 | 35.2 | +0.99 | 2.92 | -9.9% |
| Out-of-sample | 94 | 39.4 | +1.20 | 3.81 | -14.3% |

2x costs: +0.95R. Demo account: **+77.6%**, max DD -11.7%. Average win +48.8% net. 5/6 gates: only 94 OOS trades
against the 100 gate. App grade **C** (86.9). Report: [[2026-11-27 Crypto Squeeze Breakout BINANCE Binance top 40 swing]].

## Read this before trusting it
- 66% of its in-sample trades sit inside a [[Crypto Trend Donchian v2]] trade on the same coin.
- Without its best 5 OOS trades the OOS expectancy is +0.09R; without ZEC, XLM, XRP and HBAR +0.43R, PF 1.98.
- Today's coin list (survivorship) favours it.

## Changelog
- v1 (2026-11-28): two in-sample tries (a relative-strength-vs-BTC rule halved the trades, dropped). One OOS look.

## Round 2 (2026-11-28, survivorship-free)
- clean holdout 401 trades, +0.30R, PF 1.50, demo +94% (DD -25%), grade D; point-in-time +0.45R, demo +330%, grade C. 60% of its trades start inside a Donchian v2 trade. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/crypto-squeeze-breakout.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Breakout Entry Timing and Failed Breakouts]]

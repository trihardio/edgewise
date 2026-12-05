---
type: strategy
status: rejected
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 1d
yaml: strategies/crypto-trend-ensemble.yaml
tags: [strategy, trend, crypto, donchian, rejected]
source: claude
updated: 2026-11-28
---
# Crypto Trend Ensemble

Built 2026-11-28 in [[2026-11-28 Crypto strategies round 2, survivorship-free]] as idea C2 of
[[2026-11-28 New strategy research]] (Zarattini, Pagani and Barbon, "Catching Crypto Trends", SFI 25-80, 2025).
**Rejected** on its one holdout look (grade D); the same bet as [[Crypto Trend Donchian v2]].

## Rules (one pre-declared variant)
Long when the close is above the prior N-day high for at least 3 of N in {20, 50, 100, 150, 250} (5 confluences,
min 3), with BTC above its 200-day SMA. Exit on a close below the prior 50-day low or a 3 ATR stop. Daily bars.

## Result
| Set | Trades | Per year | Win % | Exp R | PF | Demo | Demo DD | Avg win | Grade |
|---|---|---|---|---|---|---|---|---|---|
| Design (seen) | 191 | 21.5 | 31.4 | +1.28 | 2.85 | +273% | -11.3% | +112% | (seen) |
| Clean holdout | 177 | 19.1 | 22.6 | +0.56 | 1.73 | +46% | -24.6% | +156% | D (66.0) |
| Point-in-time top 40 | 368 | 39.7 | 27.2 | +0.94 | 2.29 | +254% | -9.6% | +129% | C (79.3) |

Fails on the holdout: 1%-path drawdown 30% (gate 25%) and holdout/design expectancy 0.44 (gate 0.5). What it does
show: slower entries roughly halve the trade count against v2 and raise the gain per trade (average win +130-156%),
and on the full point-in-time universe it had the smallest demo drawdown of the trend set (-9.6%, the 15% halt never
hit). 92.9% of its trades start inside a v2 trade: no diversification. Restorable by editing the status line if a
forward test of the trend bet ever wants a lower-turnover form.

## Changes
- 2026-11-28: created and set to `status: rejected` (clean holdout D).

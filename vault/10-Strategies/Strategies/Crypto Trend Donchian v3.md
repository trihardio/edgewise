---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness), Binance top 40 (batch)]
timeframe: 1d
yaml: strategies/crypto-trend-donchian-v3.yaml
tags: [strategy, trend, crypto, btc-filter, survivorship-free]
source: claude
updated: 2026-11-28
---
# Crypto Trend Donchian v3

Built 2026-11-28 in [[2026-11-28 Crypto strategies round 2, survivorship-free]]. Version 3 of [[Crypto Trend Donchian v2]]
(same entry); concepts: [[Quant]]. A forward-test candidate, not a proven edge.

## Hypothesis
Same as v2: time-series momentum in coins, taken only while BTC is above its 200-day average. Two changes:
- **1.5 ATR stop instead of 3 ATR.** At 1% risk a trade the stop distance sets the position size. The demo account
  holds at most about 5 trades (5% max open risk), so with a 3 ATR stop (often 15-25% away on an alt) it had only about
  a quarter of its balance in coins. Half the stop distance buys twice the position. More stop-outs (win rate 37% to
  27%), but the winners are the same trends held with more money.
- **Exit when BTC closes under its own 200-day average** (besides the close under the prior 10-day low).

## Rules (signal on bar close, fill at next open)
- Long: close above the prior 20-day high, close above the 100-day EMA, BTC above its 200-day SMA; 3 of 5 confluences
  (ADX(14) > 20, RVOL(20) > 1.5, close in the top 40% of the bar, efficiency(20) > 0.3, BTC up over 20 days).
- Exit: close below the prior 10-day low, or BTC closes under its 200-day SMA; stop 1.5 ATR(14). No target. Long only.

## Results (research harness, official engine and costs; see the round 2 note for the protocol)
| Set | Trades | Per year | Win % | Exp R | PF | Demo ($10k) | Demo max DD | Grade |
|---|---|---|---|---|---|---|---|---|
| Design (seen: D-094 coins while top 40) | 510 | 57.3 | 26.5 | +0.92 | 2.31 | +450% | -19.9% | (seen) |
| **Clean holdout** (unseen coins and years) | 524 | 56.5 | 21.8 | +0.46 | 1.61 | +336% | **-47.3%** | **C** (57.1) |
| Point-in-time top 40, 2017-2026 | 1034 | 111.4 | 24.1 | +0.68 | 1.94 | +444% | -28.5% | C (73.6) |
| Official batch, D-094 coins and window (job `6839e639be75`) | 187 OOS | | 27.8 | +1.24 | 2.83 | +79.5% | -14.3% | C (81.6) |

v2 on the same clean holdout: +0.32R, demo +117%, demo DD -25.8%, grade D. Under the rule fixed before the look, v3
replaces v2 (higher holdout demo, grade not lower). Trades netting +10% or more: 14.7% (holdout).

## Read this before trusting it
- **Drawdown doubles.** Demo max drawdown -47% on the holdout and -28.5% on the point-in-time universe (v2: -26% and
  -18%). The 15% drawdown halt in `config/risk.yaml` would have paused the account in 2020 (it is reported, not
  applied, in the demo). The pooled 1%-risk path drawdown is -63%, so the 25% gate fails and the grade is C at best.
- **Carried by a few coins on the holdout:** resampling whole coins puts the holdout expectancy at -0.01R at the 5th
  percentile; without its 6 best coins it is -0.16R. On the full point-in-time universe it holds (+0.38R at the 5th
  percentile, +0.23R without the best 8 coins).
- **Mostly 2020-2021.** Holdout by year: 2019 -0.38R, 2020 +2.05R, 2021 +0.55R, 2023 -0.30R, 2024 -0.26R, 2025
  -0.54R, 2026 -0.60R. The holdout is coins not in today's top 40, which in 2023-2026 are mostly fading coins (the
  survivorship bias turned around), so recent years are tilted against it; the point-in-time universe has 2023
  +0.40R, 2024 +0.36R, 2025 -0.37R, 2026 +0.71R.
- One bet with v1, v2, Pullback and Squeeze: 98.5% of v3's trades start inside a v2 trade on the same coin.
- Tight stops on alts gap: slippage beyond the modelled 10 bps on stop orders in fast markets would hurt v3 more than v2.

## Changes
- 2026-11-28: created (crypto round 2, D-094 follow-up).

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/crypto-trend-donchian-v3.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Breakout Entry Timing and Failed Breakouts]]

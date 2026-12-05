---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 1d
yaml: strategies/crypto-trend-donchian-v7.yaml
tags: [strategy, trend, crypto, btc-filter, survivorship-free, sizing]
source: claude
updated: 2026-12-03
---
# Crypto Trend Donchian v7

[[Crypto Trend Donchian v3]] with a 1h confirmation entry (`entry.confirm`: a bullish CISD on 1h within 24 bars of the daily close, stop under the 12-bar 1h low, never wider than v3's), sized at **0.15%** risk a trade. `entry.confirm` is not in the live scan or paper orders yet. Built 2026-12-03 in [[2026-12-03 Lower-timeframe confirmation entries]] (section "Position size as the
drawdown fix").

## Hypothesis
v3's only failed gates were drawdown and Monte Carlo, and both scale with the risk a trade. A smaller risk should pass
them and keep more of the return than the guard did ([[Crypto Trend Donchian v5]]: +4.8% out of sample).

## Rules
- Signals, exits and stop: v3's (signal on bar close, fill at the next open).
- Risk a trade: picked on in-sample data only. It is the largest step of 0.05% (at most `config/risk.yaml`'s 1%)
  whose in-sample demo max drawdown is at most 25% and in-sample Monte Carlo dd95 at most 35%. Frozen, then one
  out-of-sample look.

## Results (crypto round 2 harness, point-in-time top 40, entries only in member months, per-coin 70/30 split)
| Set | Trades | Win | Break-even win | Expectancy | PF | Demo return | Demo max DD | Monte Carlo dd95 |
|---|---|---|---|---|---|---|---|---|
| In sample | 1065 | 12.9% | 9% | +0.52R | 1.57 | +101.4% | -24.5% | 28.4% |
| Out of sample | 221 | 20.4% | 8% | +1.71R | 2.99 | +67.9% | -7.5% | 10.8% |

- Every `config/risk.yaml` backtest gate passed out of sample, pooled.
- Demo return by year, out of sample: 2019 -0.3%, 2020 +43.7%, 2021 -0.3%, 2023 +0.3%, 2024 -4.9%, 2025 +9.8%, 2026 +12.3%.

## Read this before trusting it
- A backtest pass only. It needs a forward test before anyone calls it profitable.
- The risk is not used live. The forward bot sizes by its own tiers in `config/screener.yaml` `forward_bot.risk_pct`
  (high 1.0%, medium 0.6%, low 0.3%). `risk.plan` caps that at `config/risk.yaml`'s 1%. Neither reads a strategy's
  `risk:` block.
- The 5% max open risk stays. At a smaller risk a trade, the demo account fits more trades at once, so its drawdown
  does not shrink in proportion.
- Most of the out-of-sample demo return came from 2020 (see the by-year line). The OOS side mixes years because the
  split is per coin.

## Round 6 (2026-12-04, [[2026-12-04 Crypto strategies round 6, brute force]])
About 47,500 trend versions (breakouts, squeezes, pullbacks, MA crosses, breadth, alt-vs-BTC and stablecoin filters): no finalist. Even in training (2017-22) the v3 breakout did not beat random days in the same regime (any-day 63.5%). v7 grades F on All Binance perps (-0.06R over 972 trades). D-150.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/crypto-trend-donchian-v7.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Breakout Entry Timing and Failed Breakouts]]

---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 1d
yaml: strategies/crypto-trend-donchian-v6.yaml
tags: [strategy, trend, crypto, btc-filter, survivorship-free, sizing]
source: claude
updated: 2026-12-03
---
# Crypto Trend Donchian v6

[[Crypto Trend Donchian v3]] unchanged, sized at **0.55%** risk a trade instead of 1%. Built 2026-12-03 in [[2026-12-03 Lower-timeframe confirmation entries]] (section "Position size as the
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
| In sample | 841 | 23.9% | 15% | +0.59R | 1.81 | +317.1% | -21.7% | 34.6% |
| Out of sample | 193 | 24.9% | 12% | +1.07R | 2.51 | +81.8% | -12.2% | 24.2% |

- Every `config/risk.yaml` backtest gate passed out of sample, pooled.
- Demo return by year, out of sample: 2019 -0.8%, 2020 +71.9%, 2021 -1.1%, 2023 -0.8%, 2024 +3.3%, 2025 +1.7%, 2026 +3.6%.

## Read this before trusting it
- A backtest pass only. It needs a forward test before anyone calls it profitable.
- The risk is not used live. The forward bot sizes by its own tiers in `config/screener.yaml` `forward_bot.risk_pct`
  (high 1.0%, medium 0.6%, low 0.3%). `risk.plan` caps that at `config/risk.yaml`'s 1%. Neither reads a strategy's
  `risk:` block.
- The 5% max open risk stays. At a smaller risk a trade, the demo account fits more trades at once, so its drawdown
  does not shrink in proportion.
- Most of the out-of-sample demo return came from 2020 (see the by-year line). The OOS side mixes years because the
  split is per coin.

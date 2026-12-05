---
type: strategy
status: backtesting
market: crypto
kind: swing
symbols: [Binance point-in-time top 40 (research harness)]
timeframe: 1d
yaml: strategies/crypto-trend-donchian-v5.yaml
tags: [strategy, trend, crypto, btc-filter, survivorship-free, managed-exits]
source: claude
updated: 2026-12-03
---
# Crypto Trend Donchian v5

[[Crypto Trend Donchian v3]] with the forward bot's guard added as `exit.manage`. Built 2026-12-03 in
[[2026-12-03 Lower-timeframe confirmation entries]] (section "Pooled point-in-time test").

## Hypothesis
v3 makes money in the pooled test but fails the drawdown gates. Taking a third off at +1R and protecting the rest
should cut the drawdown. The price is most of the return.

## Rules (signal on bar close, fill at next open)
- Entry, exits and stop: exactly v3's.
- Managed: 33% closes at +1R and the stop moves to break-even; at +2R the stop moves to +1R.
- This variant was fixed before the test, not tuned. It is the forward bot's guard from
  [[2026-12-03 Sniper limit entries and the bot guard]].

## Results (crypto round 2 harness, point-in-time top 40, entries only in member months, per-coin 70/30 split)
| Set | Trades | Win | Break-even win | Expectancy | PF | Demo return | Demo max DD | Monte Carlo dd95 |
|---|---|---|---|---|---|---|---|---|
| In sample | 1071 | 48.9% | 43% | +0.15R | 1.29 | +106.9% | -19.2% | – |
| Out of sample | 244 | 55.3% | 46% | +0.20R | 1.44 | +4.8% | -11.0% | 27.4% |

- Every `config/risk.yaml` backtest gate passed, pooled. v3 plain failed two of them (drawdown, Monte Carlo).
- The cost is return: out of sample the demo account made +4.8% against +161.5% for v3 plain.
- By entry year, expectancy was positive in 5 of 7 years. It was negative in 2019 (-0.07R) and 2025 (-0.09R).
  2018 and 2022 had no trades: BTC closed above its 200-day average on 9 days of 2018 and none of 2022.

## Read this before trusting it
- A backtest pass only. It needs a forward test before anyone calls it profitable.
- Win rate 55.3% is under Rassam's 60% bar.
- The live scan and the paper bot do not trade v5 yet.

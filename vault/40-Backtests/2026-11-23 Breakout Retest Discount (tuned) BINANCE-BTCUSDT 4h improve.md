---
type: improve
strategy: Breakout Retest Discount (tuned)
spec: strategies/breakout-retest-discount.yaml
symbol: BINANCE:BTCUSDT
timeframe: 4h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: Breakout Retest Discount (tuned) · BINANCE:BTCUSDT · 4h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'n': 5, 'within': 25, 'min_score': 2, 'rr': 2}` | 0.04 | 0.02 | 97 |
| 2 | `{'n': 5, 'within': 50, 'min_score': 2, 'rr': 2}` | 0.03 | 0.02 | 99 |
| 3 | `{'n': 5, 'within': 100, 'min_score': 2, 'rr': 2}` | 0.04 | 0.02 | 100 |
| 4 | `{'n': 5, 'within': 25, 'min_score': 1, 'rr': 2}` | 0.03 | -0.00 | 129 |
| 5 | `{'n': 5, 'within': 50, 'min_score': 1, 'rr': 2}` | 0.03 | -0.00 | 133 |
| 6 | `{'n': 5, 'within': 100, 'min_score': 1, 'rr': 2}` | 0.04 | -0.00 | 134 |
| 7 | `{'n': 5, 'within': 100, 'min_score': 2, 'rr': 2.5}` | 0.02 | -0.01 | 98 |
| 8 | `{'n': 5, 'within': 25, 'min_score': 2, 'rr': 2.5}` | 0.01 | -0.01 | 96 |

## Chosen settings: `{'n': 5, 'within': 25, 'min_score': 2, 'rr': 2}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 97 | 39 | 136 |
| Win rate % | 42.27 | 43.59 | 41.91 |
| Expectancy (R) | 0.04 | 0.07 | -0.01 |
| Profit factor | 1.06 | 1.13 | 0.97 |
| Max drawdown % | -5.72 | -4.15 | -10.47 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✓, must_survive_2x_costs ✗. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 Breakout Retest Discount (tuned) BINANCE-BTCUSDT 4h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2021-05-18 → 2022-10-04 | `{'n': 5, 'within': 25, 'min_score': 0, 'rr': 3}` | 37 | -0.55 |
| 2 | 2022-10-04 → 2024-02-20 | `{'n': 5, 'within': 25, 'min_score': 2, 'rr': 2}` | 31 | 0.11 |
| 3 | 2024-02-20 → 2025-07-07 | `{'n': 5, 'within': 25, 'min_score': 2, 'rr': 2}` | 27 | -0.38 |
| 4 | 2025-07-07 → 2026-11-23 | `{'n': 5, 'within': 100, 'min_score': 0, 'rr': 2}` | 36 | 0.24 |

2 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 3.1%, 95th percentile 6.5% (limit 35%: pass); 37.5% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


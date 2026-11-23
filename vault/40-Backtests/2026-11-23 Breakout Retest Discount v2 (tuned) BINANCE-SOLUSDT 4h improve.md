---
type: improve
strategy: Breakout Retest Discount v2 (tuned)
spec: strategies/breakout-retest-discount-v2.yaml
symbol: BINANCE:SOLUSDT
timeframe: 4h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: Breakout Retest Discount v2 (tuned) · BINANCE:SOLUSDT · 4h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 3}` | 0.14 | 0.11 | 74 |
| 2 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 3}` | 0.12 | 0.11 | 80 |
| 3 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 4}` | 0.12 | 0.09 | 74 |
| 4 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 5}` | 0.13 | 0.09 | 74 |
| 5 | `{'n': 12, 'adx_min': 20, 'min_score': 1, 'rr': 3}` | 0.11 | 0.09 | 94 |
| 6 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 5}` | 0.11 | 0.09 | 80 |
| 7 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 4}` | 0.10 | 0.09 | 80 |
| 8 | `{'n': 12, 'adx_min': 15, 'min_score': 1, 'rr': 3}` | 0.09 | 0.09 | 101 |

## Chosen settings: `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 3}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 74 | 26 | 100 |
| Win rate % | 39.19 | 34.62 | 37.00 |
| Expectancy (R) | 0.14 | 0.20 | 0.13 |
| Profit factor | 1.87 | 2.24 | 1.80 |
| Max drawdown % | -1.46 | -0.79 | -2.14 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✓, max_drawdown_pct ✓, min_expectancy_r ✓, min_oos_to_is_ratio ✓, must_survive_2x_costs ✓. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 Breakout Retest Discount v2 (tuned) BINANCE-SOLUSDT 4h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2021-11-29 → 2023-02-27 | `{'n': 5, 'adx_min': 20, 'min_score': 0, 'rr': 5}` | 44 | 0.04 |
| 2 | 2023-02-27 → 2024-05-27 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 3}` | 18 | 0.12 |
| 3 | 2024-05-27 → 2025-08-25 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 3}` | 23 | -0.12 |
| 4 | 2025-08-25 → 2026-11-23 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 3}` | 19 | 0.30 |

3 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 0.8%, 95th percentile 1.8% (limit 35%: pass); 10.2% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


---
type: improve
strategy: Breakout Retest Discount v2 (tuned)
spec: strategies/breakout-retest-discount-v2.yaml
symbol: BINANCE:ETHUSDT
timeframe: 4h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: Breakout Retest Discount v2 (tuned) · BINANCE:ETHUSDT · 4h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'n': 12, 'adx_min': 25, 'min_score': 1, 'rr': 3}` | 0.11 | 0.07 | 64 |
| 2 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 3}` | 0.12 | 0.06 | 67 |
| 3 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 4}` | 0.10 | 0.06 | 67 |
| 4 | `{'n': 12, 'adx_min': 25, 'min_score': 1, 'rr': 4}` | 0.09 | 0.06 | 64 |
| 5 | `{'n': 12, 'adx_min': 25, 'min_score': 2, 'rr': 3}` | 0.15 | 0.06 | 46 |
| 6 | `{'n': 12, 'adx_min': 25, 'min_score': 2, 'rr': 4}` | 0.12 | 0.06 | 46 |
| 7 | `{'n': 12, 'adx_min': 25, 'min_score': 1, 'rr': 5}` | 0.09 | 0.04 | 64 |
| 8 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 5}` | 0.09 | 0.04 | 67 |

## Chosen settings: `{'n': 12, 'adx_min': 25, 'min_score': 1, 'rr': 3}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 64 | 28 | 92 |
| Win rate % | 37.50 | 28.57 | 30.43 |
| Expectancy (R) | 0.11 | -0.09 | 0.03 |
| Profit factor | 2.04 | 0.29 | 1.21 |
| Max drawdown % | -0.98 | -1.84 | -2.09 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✓. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 Breakout Retest Discount v2 (tuned) BINANCE-ETHUSDT 4h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2021-11-29 → 2023-02-27 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 3}` | 23 | 0.21 |
| 2 | 2023-02-27 → 2024-05-27 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 3}` | 16 | 0.11 |
| 3 | 2024-05-27 → 2025-08-25 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 3}` | 12 | 0.02 |
| 4 | 2025-08-25 → 2026-11-23 | `{'n': 12, 'adx_min': 25, 'min_score': 0, 'rr': 3}` | 21 | -0.10 |

3 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 1.3%, 95th percentile 1.9% (limit 35%: pass); 99.5% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


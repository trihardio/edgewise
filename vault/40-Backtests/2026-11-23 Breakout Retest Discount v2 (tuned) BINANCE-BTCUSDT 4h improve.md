---
type: improve
strategy: Breakout Retest Discount v2 (tuned)
spec: strategies/breakout-retest-discount-v2.yaml
symbol: BINANCE:BTCUSDT
timeframe: 4h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: Breakout Retest Discount v2 (tuned) · BINANCE:BTCUSDT · 4h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'n': 12, 'adx_min': 20, 'min_score': 1, 'rr': 5}` | 0.13 | 0.08 | 80 |
| 2 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 5}` | 0.13 | 0.07 | 52 |
| 3 | `{'n': 12, 'adx_min': 20, 'min_score': 1, 'rr': 4}` | 0.10 | 0.07 | 80 |
| 4 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 4}` | 0.11 | 0.07 | 52 |
| 5 | `{'n': 12, 'adx_min': 15, 'min_score': 1, 'rr': 5}` | 0.09 | 0.07 | 88 |
| 6 | `{'n': 12, 'adx_min': 20, 'min_score': 0, 'rr': 5}` | 0.11 | 0.06 | 86 |
| 7 | `{'n': 12, 'adx_min': 15, 'min_score': 2, 'rr': 5}` | 0.09 | 0.06 | 58 |
| 8 | `{'n': 12, 'adx_min': 15, 'min_score': 1, 'rr': 4}` | 0.07 | 0.06 | 88 |

## Chosen settings: `{'n': 12, 'adx_min': 20, 'min_score': 1, 'rr': 5}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 80 | 42 | 122 |
| Win rate % | 32.50 | 19.05 | 21.31 |
| Expectancy (R) | 0.13 | 0.03 | 0.06 |
| Profit factor | 2.03 | 1.18 | 1.34 |
| Max drawdown % | -1.56 | -2.63 | -3.35 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✓. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 Breakout Retest Discount v2 (tuned) BINANCE-BTCUSDT 4h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2021-11-29 → 2023-02-27 | `{'n': 5, 'adx_min': 20, 'min_score': 1, 'rr': 3}` | 31 | -0.28 |
| 2 | 2023-02-27 → 2024-05-27 | `{'n': 12, 'adx_min': 20, 'min_score': 0, 'rr': 5}` | 26 | 0.20 |
| 3 | 2024-05-27 → 2025-08-25 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 4}` | 16 | 0.01 |
| 4 | 2025-08-25 → 2026-11-23 | `{'n': 12, 'adx_min': 20, 'min_score': 2, 'rr': 4}` | 22 | 0.05 |

3 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 1.9%, 95th percentile 3.2% (limit 35%: pass); 46.4% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


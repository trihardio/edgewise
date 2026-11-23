---
type: improve
strategy: SMC SR Flip POI v2 (tuned)
spec: strategies/smc-sr-flip-poi-v2.yaml
symbol: BINANCE:BTCUSDT
timeframe: 1h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: SMC SR Flip POI v2 (tuned) · BINANCE:BTCUSDT · 1h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'touches': 3, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 2}` | 0.14 | 0.09 | 100 |
| 2 | `{'touches': 3, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 4}` | 0.11 | 0.08 | 99 |
| 3 | `{'touches': 3, 'adx_min': 20, 'stop_atr': 4.0, 'rr': 4}` | 0.12 | 0.08 | 84 |
| 4 | `{'touches': 3, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 3}` | 0.13 | 0.08 | 99 |
| 5 | `{'touches': 3, 'adx_min': 20, 'stop_atr': 4.0, 'rr': 2}` | 0.08 | 0.07 | 87 |
| 6 | `{'touches': 2, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 2}` | 0.10 | 0.07 | 197 |
| 7 | `{'touches': 2, 'adx_min': 20, 'stop_atr': 4.0, 'rr': 4}` | 0.11 | 0.07 | 163 |
| 8 | `{'touches': 3, 'adx_min': 20, 'stop_atr': 4.0, 'rr': 3}` | 0.09 | 0.07 | 84 |

## Chosen settings: `{'touches': 3, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 2}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 100 | 51 | 151 |
| Win rate % | 44.00 | 39.22 | 40.40 |
| Expectancy (R) | 0.14 | -0.06 | -0.03 |
| Profit factor | 1.26 | 0.90 | 0.94 |
| Max drawdown % | -4.09 | -5.08 | -7.27 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 SMC SR Flip POI v2 (tuned) BINANCE-BTCUSDT 1h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2022-12-24 → 2023-12-17 | `{'touches': 3, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 3}` | 19 | -0.06 |
| 2 | 2023-12-17 → 2024-12-08 | `{'touches': 2, 'adx_min': 20, 'stop_atr': 4.0, 'rr': 4}` | 57 | -0.14 |
| 3 | 2024-12-08 → 2025-12-01 | `{'touches': 2, 'adx_min': 15, 'stop_atr': 4.0, 'rr': 2}` | 57 | 0.29 |
| 4 | 2025-12-01 → 2026-11-23 | `{'touches': 2, 'adx_min': 20, 'stop_atr': 4.0, 'rr': 4}` | 65 | -0.32 |

1 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 5.4%, 95th percentile 10.2% (limit 35%: pass); 63.3% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


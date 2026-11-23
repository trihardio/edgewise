---
type: improve
strategy: ICT Silver Bullet v2 (tuned)
spec: strategies/ict-silver-bullet-v2.yaml
symbol: BINANCE:BTCUSDT
timeframe: 15m
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: ICT Silver Bullet v2 (tuned) · BINANCE:BTCUSDT · 15m

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'sweep_lb': 8, 'stop_lb': 16, 'min_score': 0, 'rr': 2}` | -0.19 | -0.22 | 81 |
| 2 | `{'sweep_lb': 8, 'stop_lb': 16, 'min_score': 1, 'rr': 2}` | -0.18 | -0.22 | 76 |
| 3 | `{'sweep_lb': 8, 'stop_lb': 8, 'min_score': 1, 'rr': 2}` | -0.19 | -0.23 | 76 |
| 4 | `{'sweep_lb': 16, 'stop_lb': 16, 'min_score': 0, 'rr': 2}` | -0.24 | -0.23 | 97 |
| 5 | `{'sweep_lb': 8, 'stop_lb': 8, 'min_score': 0, 'rr': 2}` | -0.21 | -0.23 | 81 |
| 6 | `{'sweep_lb': 16, 'stop_lb': 16, 'min_score': 1, 'rr': 2}` | -0.22 | -0.24 | 93 |
| 7 | `{'sweep_lb': 4, 'stop_lb': 16, 'min_score': 0, 'rr': 2}` | -0.24 | -0.24 | 54 |
| 8 | `{'sweep_lb': 8, 'stop_lb': 16, 'min_score': 0, 'rr': 1.5}` | -0.25 | -0.25 | 81 |

## Chosen settings: `{'sweep_lb': 8, 'stop_lb': 16, 'min_score': 0, 'rr': 2}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 81 | 31 | 112 |
| Win rate % | 40.74 | 54.84 | 36.61 |
| Expectancy (R) | -0.19 | 0.05 | -0.41 |
| Profit factor | 0.66 | 1.12 | 0.40 |
| Max drawdown % | -8.94 | -1.64 | -20.37 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 ICT Silver Bullet v2 (tuned) BINANCE-BTCUSDT 15m]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2025-05-19 → 2025-10-04 | `{'sweep_lb': 16, 'stop_lb': 4, 'min_score': 2, 'rr': 1}` | 23 | -0.38 |
| 2 | 2025-10-04 → 2026-02-19 | `{'sweep_lb': 8, 'stop_lb': 4, 'min_score': 0, 'rr': 1}` | 35 | -0.19 |
| 3 | 2026-02-19 → 2026-07-08 | `{'sweep_lb': 8, 'stop_lb': 16, 'min_score': 1, 'rr': 2}` | 18 | 0.11 |
| 4 | 2026-07-08 → 2026-11-23 | `{'sweep_lb': 8, 'stop_lb': 16, 'min_score': 1, 'rr': 2}` | 17 | -0.16 |

1 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 2.3%, 95th percentile 4.9% (limit 35%: pass); 40.1% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


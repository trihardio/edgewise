---
type: improve
strategy: SMC SR Flip POI (tuned)
spec: strategies/smc-sr-flip-poi.yaml
symbol: BINANCE:BTCUSDT
timeframe: 1h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: SMC SR Flip POI (tuned) · BINANCE:BTCUSDT · 1h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | -0.02 | -0.05 | 622 |
| 2 | `{'touches': 2, 'within': 30, 'stop_atr': 2.0, 'rr': 3}` | -0.03 | -0.06 | 635 |
| 3 | `{'touches': 4, 'within': 60, 'stop_atr': 2.0, 'rr': 2}` | -0.04 | -0.06 | 137 |
| 4 | `{'touches': 3, 'within': 30, 'stop_atr': 2.0, 'rr': 3}` | -0.03 | -0.07 | 335 |
| 5 | `{'touches': 3, 'within': 60, 'stop_atr': 2.0, 'rr': 3}` | -0.02 | -0.07 | 337 |
| 6 | `{'touches': 2, 'within': 60, 'stop_atr': 2.0, 'rr': 3}` | -0.05 | -0.07 | 643 |
| 7 | `{'touches': 4, 'within': 60, 'stop_atr': 2.0, 'rr': 3}` | -0.07 | -0.07 | 135 |
| 8 | `{'touches': 3, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | -0.00 | -0.07 | 325 |

## Chosen settings: `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 622 | 288 | 930 |
| Win rate % | 33.92 | 29.51 | 30.11 |
| Expectancy (R) | -0.02 | -0.16 | -0.30 |
| Profit factor | 0.97 | 0.80 | 0.71 |
| Max drawdown % | -15.07 | -27.15 | -75.37 |

Gates (out-of-sample, config/risk.yaml): min_trades ✓, min_profit_factor ✗, max_drawdown_pct ✗, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **REJECT**.
Backtest report: [[2026-11-23 SMC SR Flip POI (tuned) BINANCE-BTCUSDT 1h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2022-12-24 → 2023-12-17 | `{'touches': 4, 'within': 30, 'stop_atr': 2.0, 'rr': 2}` | 30 | -0.29 |
| 2 | 2023-12-17 → 2024-12-08 | `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 185 | 0.02 |
| 3 | 2024-12-08 → 2025-12-01 | `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 203 | -0.03 |
| 4 | 2025-12-01 → 2026-11-23 | `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 188 | -0.28 |

1 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 26.6%, 95th percentile 39.4% (limit 35%: fail); 96.8% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


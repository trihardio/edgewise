---
type: improve
strategy: SMC SR Flip POI (tuned)
spec: strategies/smc-sr-flip-poi.yaml
symbol: BINANCE:BTCUSDT
timeframe: 1h
date: 2026-11-24
verdict: not proven
tags: [backtest, improve]
---
# Improve: SMC SR Flip POI (tuned) · BINANCE:BTCUSDT · 1h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | -0.02 | -0.02 | 623 |
| 2 | `{'touches': 2, 'within': 60, 'stop_atr': 2.0, 'rr': 3}` | -0.05 | -0.05 | 644 |
| 3 | `{'touches': 3, 'within': 15, 'stop_atr': 2.0, 'rr': 2}` | -0.11 | -0.05 | 375 |
| 4 | `{'touches': 4, 'within': 30, 'stop_atr': 2.0, 'rr': 2}` | -0.08 | -0.06 | 134 |
| 5 | `{'touches': 3, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 0.00 | -0.07 | 326 |
| 6 | `{'touches': 4, 'within': 60, 'stop_atr': 2.0, 'rr': 2}` | -0.04 | -0.07 | 137 |
| 7 | `{'touches': 2, 'within': 60, 'stop_atr': 2.0, 'rr': 2}` | -0.08 | -0.07 | 742 |
| 8 | `{'touches': 3, 'within': 60, 'stop_atr': 2.0, 'rr': 2}` | -0.10 | -0.08 | 387 |

## Chosen settings: `{'touches': 2, 'within': 15, 'stop_atr': 2.0, 'rr': 3}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 623 | 288 | 931 |
| Win rate % | 34.03 | 29.17 | 30.08 |
| Expectancy (R) | -0.02 | -0.18 | -0.30 |
| Profit factor | 0.97 | 0.79 | 0.71 |
| Max drawdown % | -15.43 | -27.15 | -75.37 |

Gates (out-of-sample, config/risk.yaml): min_trades ✓, min_profit_factor ✗, max_drawdown_pct ✗, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **REJECT**.
Backtest report: [[2026-11-24 SMC SR Flip POI (tuned) BINANCE-BTCUSDT 1h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2022-12-24 → 2023-12-17 | `{'touches': 4, 'within': 30, 'stop_atr': 2.0, 'rr': 2}` | 30 | -0.29 |
| 2 | 2023-12-17 → 2024-12-09 | `{'touches': 3, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 102 | 0.00 |
| 3 | 2024-12-09 → 2025-12-02 | `{'touches': 3, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 126 | -0.10 |
| 4 | 2025-12-02 → 2026-11-24 | `{'touches': 3, 'within': 15, 'stop_atr': 2.0, 'rr': 3}` | 89 | -0.40 |

1 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 27.9%, 95th percentile 40.4% (limit 35%: fail); 97.0% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


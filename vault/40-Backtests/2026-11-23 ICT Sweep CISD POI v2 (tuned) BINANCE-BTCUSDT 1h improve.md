---
type: improve
strategy: ICT Sweep CISD POI v2 (tuned)
spec: strategies/ict-sweep-cisd-poi-v2.yaml
symbol: BINANCE:BTCUSDT
timeframe: 1h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: ICT Sweep CISD POI v2 (tuned) · BINANCE:BTCUSDT · 1h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'sweep_lb': 72, 'cisd_lb': 2, 'min_stop_pct': 1.5, 'rr': 1.5}` | -0.04 | -0.05 | 251 |
| 2 | `{'sweep_lb': 24, 'cisd_lb': 1, 'min_stop_pct': 0.6, 'rr': 3.5}` | -0.02 | -0.06 | 167 |
| 3 | `{'sweep_lb': 72, 'cisd_lb': 3, 'min_stop_pct': 1.5, 'rr': 1.5}` | -0.03 | -0.06 | 301 |
| 4 | `{'sweep_lb': 72, 'cisd_lb': 3, 'min_stop_pct': 1.0, 'rr': 1.5}` | -0.05 | -0.06 | 316 |
| 5 | `{'sweep_lb': 72, 'cisd_lb': 2, 'min_stop_pct': 1.0, 'rr': 1.5}` | -0.06 | -0.06 | 266 |
| 6 | `{'sweep_lb': 72, 'cisd_lb': 1, 'min_stop_pct': 1.5, 'rr': 1.5}` | -0.05 | -0.06 | 213 |
| 7 | `{'sweep_lb': 72, 'cisd_lb': 1, 'min_stop_pct': 1.0, 'rr': 1.5}` | -0.05 | -0.06 | 224 |
| 8 | `{'sweep_lb': 72, 'cisd_lb': 2, 'min_stop_pct': 0.6, 'rr': 1.5}` | -0.06 | -0.07 | 272 |

## Chosen settings: `{'sweep_lb': 72, 'cisd_lb': 2, 'min_stop_pct': 1.5, 'rr': 1.5}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 251 | 106 | 357 |
| Win rate % | 45.82 | 44.34 | 40.34 |
| Expectancy (R) | -0.04 | 0.02 | -0.08 |
| Profit factor | 0.88 | 1.07 | 0.76 |
| Max drawdown % | -6.10 | -4.89 | -14.99 |

Gates (out-of-sample, config/risk.yaml): min_trades ✓, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **REJECT**.
Backtest report: [[2026-11-23 ICT Sweep CISD POI v2 (tuned) BINANCE-BTCUSDT 1h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2022-12-24 → 2023-12-17 | `{'sweep_lb': 72, 'cisd_lb': 3, 'min_stop_pct': 0.6, 'rr': 1.5}` | 97 | 0.02 |
| 2 | 2023-12-17 → 2024-12-08 | `{'sweep_lb': 72, 'cisd_lb': 3, 'min_stop_pct': 0.6, 'rr': 1.5}` | 94 | -0.03 |
| 3 | 2024-12-08 → 2025-12-01 | `{'sweep_lb': 72, 'cisd_lb': 1, 'min_stop_pct': 1.5, 'rr': 1.5}` | 65 | -0.09 |
| 4 | 2025-12-01 → 2026-11-23 | `{'sweep_lb': 24, 'cisd_lb': 1, 'min_stop_pct': 0.6, 'rr': 3.5}` | 49 | 0.34 |

2 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 3.8%, 95th percentile 7.7% (limit 35%: pass); 40.6% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


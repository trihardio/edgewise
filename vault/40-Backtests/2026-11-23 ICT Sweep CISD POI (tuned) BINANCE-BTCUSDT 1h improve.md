---
type: improve
strategy: ICT Sweep CISD POI (tuned)
spec: strategies/ict-sweep-cisd-poi.yaml
symbol: BINANCE:BTCUSDT
timeframe: 1h
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: ICT Sweep CISD POI (tuned) · BINANCE:BTCUSDT · 1h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 1, 'rr': 1.5}` | -0.12 | -0.15 | 583 |
| 2 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 0, 'rr': 1.5}` | -0.11 | -0.15 | 625 |
| 3 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 0, 'rr': 2.5}` | -0.15 | -0.15 | 587 |
| 4 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 1, 'rr': 2.5}` | -0.14 | -0.16 | 551 |
| 5 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 0, 'rr': 3.5}` | -0.14 | -0.17 | 570 |
| 6 | `{'sweep_lb': 12, 'cisd_lb': 3, 'min_score': 0, 'rr': 1.5}` | -0.17 | -0.17 | 582 |
| 7 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 1, 'rr': 3.5}` | -0.13 | -0.17 | 538 |
| 8 | `{'sweep_lb': 12, 'cisd_lb': 3, 'min_score': 0, 'rr': 2.5}` | -0.16 | -0.17 | 545 |

## Chosen settings: `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 1, 'rr': 1.5}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 583 | 277 | 862 |
| Win rate % | 42.02 | 42.60 | 39.10 |
| Expectancy (R) | -0.12 | -0.15 | -0.28 |
| Profit factor | 0.78 | 0.74 | 0.58 |
| Max drawdown % | -33.60 | -20.77 | -70.70 |

Gates (out-of-sample, config/risk.yaml): min_trades ✓, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **REJECT**.
Backtest report: [[2026-11-23 ICT Sweep CISD POI (tuned) BINANCE-BTCUSDT 1h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2022-12-24 → 2023-12-17 | `{'sweep_lb': 6, 'cisd_lb': 3, 'min_score': 0, 'rr': 3.5}` | 137 | -0.29 |
| 2 | 2023-12-17 → 2024-12-08 | `{'sweep_lb': 12, 'cisd_lb': 3, 'min_score': 1, 'rr': 1.5}` | 168 | -0.18 |
| 3 | 2024-12-08 → 2025-12-01 | `{'sweep_lb': 12, 'cisd_lb': 3, 'min_score': 1, 'rr': 1.5}` | 164 | -0.25 |
| 4 | 2025-12-01 → 2026-11-23 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 1, 'rr': 2.5}` | 162 | -0.09 |

0 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 22.2%, 95th percentile 31.9% (limit 35%: pass); 99.2% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


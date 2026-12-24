---
type: improve
strategy: ICT Sweep CISD POI v4 tight stop managed (tuned)
spec: strategies/ict-sweep-cisd-poi-v4.yaml
symbol: BYBIT:TAOUSDT.P
timeframe: 1d
date: 2026-12-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: ICT Sweep CISD POI v4 tight stop managed (tuned) · BYBIT:TAOUSDT.P · 1d

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'sweep_lb': 24, 'cisd_lb': 12, 'min_score': 0, 'rr': 2.5}` | -0.10 | -0.04 | 55 |
| 2 | `{'sweep_lb': 24, 'cisd_lb': 12, 'min_score': 0, 'rr': 1.5}` | -0.11 | -0.06 | 57 |
| 3 | `{'sweep_lb': 24, 'cisd_lb': 6, 'min_score': 0, 'rr': 2.5}` | 0.21 | – | 35 |
| 4 | `{'sweep_lb': 24, 'cisd_lb': 6, 'min_score': 1, 'rr': 1.5}` | 0.14 | – | 33 |
| 5 | `{'sweep_lb': 24, 'cisd_lb': 6, 'min_score': 0, 'rr': 1.5}` | 0.09 | – | 40 |
| 6 | `{'sweep_lb': 24, 'cisd_lb': 6, 'min_score': 0, 'rr': 3.5}` | 0.08 | – | 31 |
| 7 | `{'sweep_lb': 12, 'cisd_lb': 12, 'min_score': 0, 'rr': 2.5}` | 0.02 | – | 34 |
| 8 | `{'sweep_lb': 12, 'cisd_lb': 12, 'min_score': 0, 'rr': 1.5}` | -0.03 | – | 35 |

## Chosen settings: `{'sweep_lb': 24, 'cisd_lb': 12, 'min_score': 0, 'rr': 2.5}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 55 | 14 | 70 |
| Win rate % | 45.45 | 57.14 | 47.14 |
| Expectancy (R) | -0.10 | -0.05 | -0.13 |
| Profit factor | 0.82 | 0.88 | 0.77 |
| Max drawdown % | -6.22 | -2.26 | -6.80 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **ITERATE**.
Backtest report: [[2026-12-23 ICT Sweep CISD POI v4 tight stop managed (tuned) BYBIT-TAOUSDT.P 1d]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2024-08-28 → 2025-03-27 | `None` | 0 | – |
| 2 | 2025-03-28 → 2025-10-25 | `{'sweep_lb': 12, 'cisd_lb': 6, 'min_score': 1, 'rr': 2.5}` | 5 | 0.13 |
| 3 | 2025-10-26 → 2026-05-25 | `{'sweep_lb': 6, 'cisd_lb': 6, 'min_score': 0, 'rr': 1.5}` | 1 | 1.09 |
| 4 | 2026-05-26 → 2026-12-23 | `{'sweep_lb': 24, 'cisd_lb': 3, 'min_score': 1, 'rr': 2.5}` | 5 | -0.44 |

2 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 1.6%, 95th percentile 3.3% (limit 35%: pass); 57.7% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


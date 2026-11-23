---
type: improve
strategy: ICT Silver Bullet (tuned)
spec: strategies/ict-silver-bullet.yaml
symbol: BINANCE:BTCUSDT
timeframe: 15m
date: 2026-11-23
verdict: not proven
tags: [backtest, improve]
---
# Improve: ICT Silver Bullet (tuned) · BINANCE:BTCUSDT · 15m

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'sweep_lb': 16, 'fvg_lb': 8, 'min_score': 2, 'rr': 1.5}` | -0.40 | -0.42 | 155 |
| 2 | `{'sweep_lb': 16, 'fvg_lb': 8, 'min_score': 2, 'rr': 2}` | -0.41 | -0.43 | 154 |
| 3 | `{'sweep_lb': 16, 'fvg_lb': 12, 'min_score': 2, 'rr': 1.5}` | -0.42 | -0.43 | 187 |
| 4 | `{'sweep_lb': 8, 'fvg_lb': 8, 'min_score': 2, 'rr': 2}` | -0.39 | -0.43 | 120 |
| 5 | `{'sweep_lb': 8, 'fvg_lb': 8, 'min_score': 2, 'rr': 1.5}` | -0.38 | -0.43 | 120 |
| 6 | `{'sweep_lb': 8, 'fvg_lb': 12, 'min_score': 2, 'rr': 2}` | -0.42 | -0.43 | 146 |
| 7 | `{'sweep_lb': 16, 'fvg_lb': 12, 'min_score': 2, 'rr': 2}` | -0.43 | -0.43 | 186 |
| 8 | `{'sweep_lb': 16, 'fvg_lb': 4, 'min_score': 2, 'rr': 1.5}` | -0.45 | -0.44 | 121 |

## Chosen settings: `{'sweep_lb': 16, 'fvg_lb': 8, 'min_score': 2, 'rr': 1.5}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 155 | 58 | 213 |
| Win rate % | 34.84 | 20.69 | 23.94 |
| Expectancy (R) | -0.40 | -0.54 | -0.79 |
| Profit factor | 0.39 | 0.28 | 0.18 |
| Max drawdown % | -23.97 | -12.32 | -50.18 |

Gates (out-of-sample, config/risk.yaml): min_trades ✗, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✗, must_survive_2x_costs ✗. Engine verdict: **ITERATE**.
Backtest report: [[2026-11-23 ICT Silver Bullet (tuned) BINANCE-BTCUSDT 15m]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2025-05-19 → 2025-10-04 | `{'sweep_lb': 8, 'fvg_lb': 4, 'min_score': 0, 'rr': 1.5}` | 44 | -0.64 |
| 2 | 2025-10-04 → 2026-02-19 | `{'sweep_lb': 16, 'fvg_lb': 4, 'min_score': 2, 'rr': 1.5}` | 38 | -0.32 |
| 3 | 2026-02-19 → 2026-07-08 | `{'sweep_lb': 16, 'fvg_lb': 8, 'min_score': 2, 'rr': 2}` | 32 | -0.38 |
| 4 | 2026-07-08 → 2026-11-23 | `{'sweep_lb': 8, 'fvg_lb': 12, 'min_score': 1, 'rr': 3}` | 41 | -0.57 |

0 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 14.8%, 95th percentile 19.6% (limit 35%: pass); 100.0% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


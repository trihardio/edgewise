---
type: improve
strategy: Gold Daily Range Breakout (tuned)
spec: strategies/gold-daily-range-breakout.yaml
symbol: COMEX:GC1!
timeframe: 1h
date: 2026-11-24
verdict: not proven
tags: [backtest, improve]
---
# Improve: Gold Daily Range Breakout (tuned) · COMEX:GC1! · 1h

**Verdict: not proven.** Search ran on the first 70% of bars only; everything below the search table is judged on data the search never saw.

## Search (in-sample)

| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |
|---|---|---|---|---|
| 1 | `{'last_weekday': 3}` | 0.01 | -0.00 | 253 |
| 2 | `{'last_weekday': 6}` | -0.02 | -0.00 | 354 |

## Chosen settings: `{'last_weekday': 3}`

| | In-sample | Out-of-sample | 2x costs |
|---|---|---|---|
| Trades | 253 | 117 | 370 |
| Win rate % | 49.41 | 47.86 | 46.76 |
| Expectancy (R) | 0.01 | 0.03 | -0.00 |
| Profit factor | 1.02 | 1.13 | 0.96 |
| Max drawdown % | -10.99 | -9.11 | -15.69 |

Gates (out-of-sample, config/risk.yaml): min_trades ✓, min_profit_factor ✗, max_drawdown_pct ✓, min_expectancy_r ✗, min_oos_to_is_ratio ✓, must_survive_2x_costs ✗. Engine verdict: **REJECT**.
Backtest report: [[2026-11-24 Gold Daily Range Breakout (tuned) COMEX-GC1! 1h]]

## Walk-forward (anchored, re-tuned each fold)

| Fold | Test window | Params | Trades | Expectancy (R) |
|---|---|---|---|---|
| 1 | 2025-04-24 → 2025-09-15 | `{'last_weekday': 3}` | 76 | -0.03 |
| 2 | 2025-09-15 → 2026-02-10 | `{'last_weekday': 3}` | 72 | -0.06 |
| 3 | 2026-02-10 → 2026-07-07 | `{'last_weekday': 3}` | 70 | 0.07 |
| 4 | 2026-07-07 → 2026-11-24 | `{'last_weekday': 3}` | 80 | 0.05 |

2 of 4 folds positive.

## Monte Carlo (out-of-sample trades resampled 2,000×)

Median max drawdown 6.2%, 95th percentile 12.2% (limit 35%: pass); 30.8% of runs end below the start.

Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on perpetuals look slightly better here than they would trade.


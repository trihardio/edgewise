---
type: backtest
strategy: "[[Gold Daily Range Breakout (tuned)]]"
symbols: [COMEX:GC1!]
timeframe: 1h
period: 2024-11-26 → 2026-11-24
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Gold Daily Range Breakout (tuned) COMEX-GC1! 1h

**Verdict: REJECT** · spec `strategies/gold-daily-range-breakout.yaml` · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot fractional

![[assets/20261124-184029-gold-daily-range-breakout-tuned-COMEX-GC1!.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 370 | 253 | 117 | 370 |
| Win rate % | 48.92 | 49.41 | 47.86 | 46.76 |
| Avg win (R) | 0.51 | 0.47 | 0.58 | 0.50 |
| Avg loss (R) | -0.45 | -0.44 | -0.47 | -0.45 |
| Expectancy (R) | 0.02 | 0.01 | 0.03 | -0.00 |
| Profit factor | 1.06 | 1.02 | 1.13 | 0.96 |
| Return % | 4.80 | 0.36 | 4.60 | -3.35 |
| CAGR % | 3.65 | 0.40 | 12.14 | -2.57 |
| Max drawdown % | -10.99 | -10.99 | -9.11 | -15.69 |
| Sharpe | 0.40 | 0.09 | 1.03 | -0.20 |
| Sortino | 0.32 | 0.08 | 0.78 | -0.16 |
| Exposure % | 44.01 | 43.11 | 46.10 | 44.02 |
| Avg bars held | 13.63 | 13.66 | 13.55 | 13.63 |
| Longest losing streak | 9 | 5 | 9 | 9 |

Out-of-sample starts **2026-04-23 14:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 117 | ✅ |
| min_profit_factor | 1.30 | 1.13 | ❌ |
| max_drawdown_pct | 25 | 9.10 | ✅ |
| min_expectancy_r | 0.15 | 0.03 | ❌ |
| min_oos_to_is_ratio | 0.50 | 2.92 | ✅ |
| must_survive_2x_costs | True | -0.00 | ❌ |

## Exits

flat_time: 326, stop: 38, target: 6

## Stop orders

Days in data 729 (no bars: 216, skipped by `when`: 116, no levels: 1). Days with orders placed: 396; with at least one fill: 338; with both legs filled: 32 (8.1% of placed days). Legs placed 792, filled 370 (2 at a gap open), cancelled unfilled at flat time 422.

Ambiguous bars (the fill bar also touched the stop, stop assumed): 6 of 370 fills. Bars where an open leg touched both stop and target: 0.

Range (entry to entry): mean 91.06 (2.26% of price), median 77.70 (1.96%). Worst day -2.04% of equity; days at or beyond the 3% daily loss limit (risk.yaml): 0; days with two losing legs: 18.

| Leg | Trades | Win % | Expectancy (R) | Sum R | Profit factor |
|---|---|---|---|---|---|
| long | 195 | 52.31 | 0.08 | 14.68 | 1.31 |
| short | 175 | 45.14 | -0.04 | -7.73 | 0.85 |

```yaml
orders:
  place_at: 00:00
  place_tz: UTC
  flat_at: '16:58'
  flat_tz: America/New_York
  when: hour('UTC') >= 22 and weekday('UTC') <= 3
  long:
    entry: day_high('UTC')
    stop: day_low('UTC')
  short:
    entry: day_low('UTC')
    stop: day_high('UTC')
```

## Rules tested

```yaml
exit: {'target': {'type': 'rr', 'value': 2}}
```

Trades: `data/results/20261124-184029-gold-daily-range-breakout-tuned-COMEX-GC1!-1h-trades.csv`

## What we learned

- 

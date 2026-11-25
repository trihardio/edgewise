---
type: backtest
strategy: "[[Gold Daily Range Breakout]]"
symbols: [COMEX:GC1!]
timeframe: 1h
period: 2024-11-26 → 2026-11-24
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Gold Daily Range Breakout COMEX-GC1! 1h

**Verdict: REJECT** · spec `strategies/gold-daily-range-breakout.yaml` · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot fractional

![[assets/20261124-184034-gold-daily-range-breakout-COMEX-GC1!.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 518 | 354 | 164 | 518 |
| Win rate % | 44.98 | 46.33 | 42.07 | 43.05 |
| Avg win (R) | 0.71 | 0.67 | 0.80 | 0.69 |
| Avg loss (R) | -0.62 | -0.60 | -0.66 | -0.63 |
| Expectancy (R) | -0.02 | -0.01 | -0.05 | -0.06 |
| Profit factor | 0.99 | 0.97 | 1.02 | 0.88 |
| Return % | -1.71 | -3.06 | 1.57 | -14.49 |
| CAGR % | -1.31 | -3.34 | 4.05 | -11.28 |
| Max drawdown % | -13.16 | -12.48 | -11.79 | -24.02 |
| Sharpe | -0.04 | -0.21 | 0.35 | -0.86 |
| Sortino | -0.03 | -0.19 | 0.30 | -0.75 |
| Exposure % | 54.20 | 53.88 | 54.94 | 54.35 |
| Avg bars held | 11.99 | 12.21 | 11.52 | 12.02 |
| Longest losing streak | 10 | 8 | 10 | 10 |

Out-of-sample starts **2026-04-23 14:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 164 | ✅ |
| min_profit_factor | 1.30 | 1.02 | ❌ |
| max_drawdown_pct | 25 | 11.80 | ✅ |
| min_expectancy_r | 0.15 | -0.05 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.06 | ❌ |

## Exits

flat_time: 362, stop: 121, target: 35

## Stop orders

Days in data 729 (no bars: 216, skipped by `when`: 20, no levels: 1). Days with orders placed: 492; with at least one fill: 434; with both legs filled: 84 (17.1% of placed days). Legs placed 984, filled 518 (3 at a gap open), cancelled unfilled at flat time 466.

Ambiguous bars (the fill bar also touched the stop, stop assumed): 33 of 518 fills. Bars where an open leg touched both stop and target: 1.

Range (entry to entry): mean 79.02 (1.97% of price), median 67.25 (1.77%). Worst day -2.04% of equity; days at or beyond the 3% daily loss limit (risk.yaml): 0; days with two losing legs: 54.

| Leg | Trades | Win % | Expectancy (R) | Sum R | Profit factor |
|---|---|---|---|---|---|
| long | 272 | 48.16 | 0.02 | 5.71 | 1.18 |
| short | 246 | 41.46 | -0.08 | -18.64 | 0.83 |

```yaml
orders:
  place_at: 00:00
  place_tz: UTC
  flat_at: '16:58'
  flat_tz: America/New_York
  when: hour('UTC') >= 22 and weekday('UTC') <= 6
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

Trades: `data/results/20261124-184034-gold-daily-range-breakout-COMEX-GC1!-1h-trades.csv`

## What we learned

- 

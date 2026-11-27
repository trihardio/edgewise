---
type: backtest
strategy: "[[IDX Foreign Accumulation]]"
symbols: [IDX:BBRI]
timeframe: 1d
period: 2022-01-03 → 2026-11-25
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-26
---
# 2026-11-26 IDX Foreign Accumulation IDX-BBRI 1d

**Verdict: ITERATE** · spec `strategies/idx-foreign-accumulation.yaml` · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100.0

![[assets/20261126-011133-idx-foreign-accumulation-IDX-BBRI.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 9 | 6 | 3 | 9 |
| Win rate % | 0.00 | 0.00 | 0.00 | 0.00 |
| Avg win (R) | 0.00 | 0.00 | 0.00 | 0.00 |
| Avg loss (R) | -0.71 | -0.67 | -0.78 | -0.80 |
| Expectancy (R) | -0.71 | -0.67 | -0.78 | -0.80 |
| Profit factor | 0.00 | 0.00 | 0.00 | 0.00 |
| Return % | -6.12 | -3.92 | -2.29 | -6.89 |
| CAGR % | -1.94 | -1.76 | -2.37 | -2.20 |
| Max drawdown % | -6.15 | -3.95 | -2.78 | -6.89 |
| Sharpe | -1.25 | -1.20 | -1.37 | -1.41 |
| Sortino | -0.60 | -0.50 | -0.86 | -0.68 |
| Exposure % | 12.01 | 11.08 | 14.16 | 12.01 |
| Avg bars held | 15.67 | 15.17 | 16.67 | 15.67 |
| Longest losing streak | 9 | 6 | 3 | 9 |

Out-of-sample starts **2025-06-16 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 3 | ❌ |
| min_profit_factor | 1.30 | 0 | ❌ |
| max_drawdown_pct | 25 | 2.80 | ✅ |
| min_expectancy_r | 0.15 | -0.78 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.80 | ❌ |

## Exits

exit_rule: 7, stop: 2

## Rules tested

```yaml
long:
  - acc
  - not prev(acc, 1)
  - breadth(50) > 0.4
  confluences (min 3.0): Foreign net buy is 5% or more of 20-session traded value, Foreign net buying on 12 or more of 20 sessions, Market breadth above 40%
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'none'}, 'time_stop_bars': 60, 'exit_when': 'close < ma50'}
```

Trades: `data/results/20261126-011133-idx-foreign-accumulation-IDX-BBRI-1d-trades.csv`

## What we learned

- 

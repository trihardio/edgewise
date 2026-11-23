---
type: backtest
strategy: "[[Breakout Retest Discount]]"
symbols: [US:SPY]
timeframe: 1d
period: 2022-01-03 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 Breakout Retest Discount US-SPY 1d

**Verdict: ITERATE** · spec `strategies/breakout-retest-discount.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-163351-breakout-retest-discount-US-SPY.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 16 | 11 | 5 | 16 |
| Win rate % | 31.25 | 36.36 | 20.00 | 31.25 |
| Avg win (R) | 1.35 | 1.08 | 2.44 | 1.30 |
| Avg loss (R) | -2.28 | -2.89 | -1.20 | -3.62 |
| Expectancy (R) | -1.14 | -1.45 | -0.47 | -2.08 |
| Profit factor | 0.57 | 0.62 | 0.51 | 0.49 |
| Return % | -2.46 | -1.29 | -1.19 | -3.24 |
| CAGR % | -0.74 | -0.55 | -1.18 | -0.97 |
| Max drawdown % | -3.27 | -3.27 | -2.45 | -3.76 |
| Sharpe | -0.46 | -0.34 | -0.74 | -0.60 |
| Sortino | -0.38 | -0.30 | -0.52 | -0.48 |
| Exposure % | 38.27 | 39.23 | 36.04 | 38.27 |
| Avg bars held | 29.38 | 30.64 | 26.60 | 29.38 |
| Longest losing streak | 4 | 4 | 4 | 4 |

Out-of-sample starts **2025-06-06 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 5 | ❌ |
| min_profit_factor | 1.30 | 0.51 | ❌ |
| max_drawdown_pct | 25 | 2.40 | ✅ |
| min_expectancy_r | 0.15 | -0.47 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -2.08 | ❌ |

## Exits

stop: 7, time_stop: 4, stop_gap: 3, target: 2

## Rules tested

```yaml
long:
  - breakout_retest_bull(3, 0.25, 50)
  confluences (min 1.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram above 0, HTF bias up
short:
  - breakout_retest_bear(3, 0.25, 50)
  confluences (min 1.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram below 0, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - swing_low(3) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'swing_high(3) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 60}
```

Trades: `data/results/20261123-163351-breakout-retest-discount-US-SPY-1d-trades.csv`

## What we learned

- 

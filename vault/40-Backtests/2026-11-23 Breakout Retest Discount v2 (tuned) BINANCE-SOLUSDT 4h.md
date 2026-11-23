---
type: backtest
strategy: "[[Breakout Retest Discount v2 (tuned)]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 4h
period: 2020-09-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 Breakout Retest Discount v2 (tuned) BINANCE-SOLUSDT 4h

**Verdict: ITERATE** · spec `strategies/breakout-retest-discount-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-142424-breakout-retest-discount-v2-tuned-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 100 | 74 | 26 | 100 |
| Win rate % | 38.00 | 39.19 | 34.62 | 37.00 |
| Avg win (R) | 0.81 | 0.74 | 1.03 | 0.81 |
| Avg loss (R) | -0.25 | -0.25 | -0.24 | -0.26 |
| Expectancy (R) | 0.15 | 0.14 | 0.20 | 0.13 |
| Profit factor | 1.97 | 1.87 | 2.24 | 1.80 |
| Return % | 7.86 | 5.14 | 2.59 | 6.88 |
| CAGR % | 1.22 | 1.16 | 1.38 | 1.07 |
| Max drawdown % | -1.95 | -1.46 | -0.79 | -2.14 |
| Sharpe | 1.06 | 0.99 | 1.23 | 0.93 |
| Sortino | 0.49 | 0.46 | 0.57 | 0.44 |
| Exposure % | 10.02 | 10.41 | 9.13 | 10.02 |
| Avg bars held | 13.68 | 13.43 | 14.38 | 13.68 |
| Longest losing streak | 6 | 6 | 5 | 6 |

Out-of-sample starts **2025-01-10 04:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 26 | ❌ |
| min_profit_factor | 1.30 | 2.24 | ✅ |
| max_drawdown_pct | 25 | 0.80 | ✅ |
| min_expectancy_r | 0.15 | 0.20 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.45 | ✅ |
| must_survive_2x_costs | True | 0.14 | ✅ |

## Exits

exit_rule: 94, target: 5, stop: 1

## Rules tested

```yaml
long:
  - breakout_retest_bull(12, 0.25, 50)
  - adx(14) > 20
  confluences (min 2.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram above 0, HTF bias up
short:
  - breakout_retest_bear(12, 0.25, 50)
  - adx(14) > 20
  confluences (min 2.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram below 0, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - swing_low(12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'swing_high(12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 3}, 'exit_when': 'close < ema(close, 21)', 'exit_short_when': 'close > ema(close, 21)', 'time_stop_bars': 120}
```

Trades: `data/results/20261123-142424-breakout-retest-discount-v2-tuned-BINANCE-SOLUSDT-4h-trades.csv`

## What we learned

- 

---
type: backtest
strategy: "[[Breakout Retest Discount v2 (tuned)]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 4h
period: 2020-09-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 Breakout Retest Discount v2 (tuned) BINANCE-ETHUSDT 4h

**Verdict: ITERATE** · spec `strategies/breakout-retest-discount-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-142413-breakout-retest-discount-v2-tuned-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 92 | 64 | 28 | 92 |
| Win rate % | 34.78 | 37.50 | 28.57 | 30.43 |
| Avg win (R) | 0.47 | 0.59 | 0.12 | 0.52 |
| Avg loss (R) | -0.17 | -0.17 | -0.17 | -0.19 |
| Expectancy (R) | 0.05 | 0.11 | -0.09 | 0.03 |
| Profit factor | 1.45 | 2.04 | 0.29 | 1.21 |
| Return % | 2.37 | 3.64 | -1.23 | 1.25 |
| CAGR % | 0.38 | 0.82 | -0.66 | 0.20 |
| Max drawdown % | -1.84 | -0.98 | -1.84 | -2.09 |
| Sharpe | 0.44 | 0.89 | -0.95 | 0.24 |
| Sortino | 0.19 | 0.43 | -0.32 | 0.11 |
| Exposure % | 8.20 | 9.17 | 5.93 | 8.20 |
| Avg bars held | 12.16 | 13.69 | 8.68 | 12.16 |
| Longest losing streak | 9 | 8 | 9 | 9 |

Out-of-sample starts **2025-01-10 04:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 28 | ❌ |
| min_profit_factor | 1.30 | 0.29 | ❌ |
| max_drawdown_pct | 25 | 1.80 | ✅ |
| min_expectancy_r | 0.15 | -0.09 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.78 | ❌ |
| must_survive_2x_costs | True | 0.03 | ✅ |

## Exits

exit_rule: 89, target: 3

## Rules tested

```yaml
long:
  - breakout_retest_bull(12, 0.25, 50)
  - adx(14) > 25
  confluences (min 1.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram above 0, HTF bias up
short:
  - breakout_retest_bear(12, 0.25, 50)
  - adx(14) > 25
  confluences (min 1.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram below 0, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - swing_low(12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'swing_high(12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 3}, 'exit_when': 'close < ema(close, 21)', 'exit_short_when': 'close > ema(close, 21)', 'time_stop_bars': 120}
```

Trades: `data/results/20261123-142413-breakout-retest-discount-v2-tuned-BINANCE-ETHUSDT-4h-trades.csv`

## What we learned

- 

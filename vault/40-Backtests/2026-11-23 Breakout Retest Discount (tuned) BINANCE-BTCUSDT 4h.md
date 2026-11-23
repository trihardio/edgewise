---
type: backtest
strategy: "[[Breakout Retest Discount (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2020-01-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 Breakout Retest Discount (tuned) BINANCE-BTCUSDT 4h

**Verdict: ITERATE** · spec `strategies/breakout-retest-discount.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-141407-breakout-retest-discount-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 136 | 97 | 39 | 136 |
| Win rate % | 42.65 | 42.27 | 43.59 | 41.91 |
| Avg win (R) | 1.31 | 1.32 | 1.28 | 1.27 |
| Avg loss (R) | -0.89 | -0.90 | -0.87 | -0.94 |
| Expectancy (R) | 0.05 | 0.04 | 0.07 | -0.01 |
| Profit factor | 1.08 | 1.06 | 1.13 | 0.97 |
| Return % | 2.88 | 1.63 | 1.23 | -0.99 |
| CAGR % | 0.41 | 0.34 | 0.59 | -0.14 |
| Max drawdown % | -8.45 | -5.72 | -4.15 | -10.47 |
| Sharpe | 0.16 | 0.14 | 0.22 | -0.04 |
| Sortino | 0.12 | 0.10 | 0.17 | -0.03 |
| Exposure % | 30.25 | 30.08 | 30.64 | 30.25 |
| Avg bars held | 33.61 | 32.80 | 35.62 | 33.61 |
| Longest losing streak | 11 | 5 | 7 | 11 |

Out-of-sample starts **2024-10-29 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 39 | ❌ |
| min_profit_factor | 1.30 | 1.13 | ❌ |
| max_drawdown_pct | 25 | 4.20 | ✅ |
| min_expectancy_r | 0.15 | 0.07 | ❌ |
| min_oos_to_is_ratio | 0.50 | 1.78 | ✅ |
| must_survive_2x_costs | True | -0.01 | ❌ |

## Exits

stop: 63, time_stop: 40, target: 32, end_of_data: 1

## Rules tested

```yaml
long:
  - breakout_retest_bull(5, 0.25, 25)
  confluences (min 2.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram above 0, HTF bias up
short:
  - breakout_retest_bear(5, 0.25, 25)
  confluences (min 2.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram below 0, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - swing_low(5) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'swing_high(5) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2}, 'time_stop_bars': 60}
```

Trades: `data/results/20261123-141407-breakout-retest-discount-tuned-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

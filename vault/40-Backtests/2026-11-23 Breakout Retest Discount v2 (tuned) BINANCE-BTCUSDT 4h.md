---
type: backtest
strategy: "[[Breakout Retest Discount v2 (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2020-09-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 Breakout Retest Discount v2 (tuned) BINANCE-BTCUSDT 4h

**Verdict: ITERATE** · spec `strategies/breakout-retest-discount-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-142401-breakout-retest-discount-v2-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 122 | 80 | 42 | 122 |
| Win rate % | 27.87 | 32.50 | 19.05 | 21.31 |
| Avg win (R) | 0.80 | 0.77 | 0.91 | 1.01 |
| Avg loss (R) | -0.18 | -0.18 | -0.18 | -0.20 |
| Expectancy (R) | 0.09 | 0.13 | 0.03 | 0.06 |
| Profit factor | 1.70 | 2.03 | 1.18 | 1.34 |
| Return % | 5.70 | 5.12 | 0.56 | 3.37 |
| CAGR % | 0.89 | 1.15 | 0.30 | 0.53 |
| Max drawdown % | -2.63 | -1.56 | -2.63 | -3.35 |
| Sharpe | 0.68 | 0.84 | 0.26 | 0.41 |
| Sortino | 0.38 | 0.48 | 0.13 | 0.23 |
| Exposure % | 11.53 | 11.68 | 11.18 | 11.53 |
| Avg bars held | 12.90 | 13.95 | 10.90 | 12.90 |
| Longest losing streak | 10 | 9 | 10 | 11 |

Out-of-sample starts **2025-01-10 04:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 42 | ❌ |
| min_profit_factor | 1.30 | 1.18 | ❌ |
| max_drawdown_pct | 25 | 2.60 | ✅ |
| min_expectancy_r | 0.15 | 0.03 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.22 | ❌ |
| must_survive_2x_costs | True | 0.06 | ✅ |

## Exits

exit_rule: 118, target: 3, stop: 1

## Rules tested

```yaml
long:
  - breakout_retest_bull(12, 0.25, 50)
  - adx(14) > 20
  confluences (min 1.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram above 0, HTF bias up
short:
  - breakout_retest_bear(12, 0.25, 50)
  - adx(14) > 20
  confluences (min 1.0): Displacement recently, Retraced 38%+ of the leg, MACD histogram below 0, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - swing_low(12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'swing_high(12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 5}, 'exit_when': 'close < ema(close, 21)', 'exit_short_when': 'close > ema(close, 21)', 'time_stop_bars': 120}
```

Trades: `data/results/20261123-142401-breakout-retest-discount-v2-tuned-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

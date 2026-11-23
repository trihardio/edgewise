---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [SYNTH:demo]
timeframe: 4h
period: 2021-01-01 → 2022-05-15
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 EMA Pullback (example) SYNTH-demo 4h

**Verdict: ITERATE** · spec `strategies/examples/ema-pullback.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-104848-ema-pullback-example-SYNTH-demo.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 109 | 71 | 38 | 109 |
| Win rate % | 34.86 | 30.99 | 42.11 | 34.86 |
| Avg win (R) | 1.86 | 1.93 | 1.76 | 1.78 |
| Avg loss (R) | -0.76 | -0.74 | -0.82 | -0.84 |
| Expectancy (R) | 0.15 | 0.09 | 0.27 | 0.08 |
| Profit factor | 1.30 | 1.16 | 1.57 | 1.13 |
| Return % | 16.75 | 5.88 | 10.27 | 7.69 |
| CAGR % | 11.97 | 6.14 | 26.84 | 5.56 |
| Max drawdown % | -9.50 | -9.39 | -9.50 | -12.38 |
| Sharpe | 1.12 | 0.65 | 2.09 | 0.56 |
| Sortino | 0.95 | 0.50 | 2.08 | 0.47 |
| Exposure % | 38.07 | 34.81 | 45.67 | 38.10 |
| Avg bars held | 10.48 | 10.30 | 10.82 | 10.49 |
| Longest losing streak | 11 | 10 | 11 | 11 |

Out-of-sample starts **2021-12-17 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 38 | ❌ |
| min_profit_factor | 1.30 | 1.57 | ✅ |
| max_drawdown_pct | 25 | 9.50 | ✅ |
| min_expectancy_r | 0.15 | 0.27 | ✅ |
| min_oos_to_is_ratio | 0.50 | 3.01 | ✅ |
| must_survive_2x_costs | True | 0.08 | ✅ |

## Exits

exit_rule: 38, target: 36, stop: 33, time_stop: 2

## Rules tested

```yaml
long:
  - close > ema_trend
  - ema_fast > ema_slow
  - low <= ema_fast
  - close > ema_fast
  - close > open
  confluences (min 1.0): RSI not overbought, Volume above average, Recent bullish FVG
short:
  - close < ema_trend
  - ema_fast < ema_slow
  - high >= ema_fast
  - close < ema_fast
  - close < open
  confluences (min 1.0): RSI not oversold, Volume above average
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 1.5}, 'target': {'type': 'rr', 'value': 2.0}, 'time_stop_bars': 40, 'exit_when': 'close < ema_slow', 'exit_short_when': 'close > ema_slow'}
```

Trades: `data/results/20261123-104848-ema-pullback-example-SYNTH-demo-4h-trades.csv`

## What we learned

- 

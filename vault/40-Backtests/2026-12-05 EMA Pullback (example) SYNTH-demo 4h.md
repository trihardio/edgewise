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
updated: 2026-12-05
---
# 2026-12-05 EMA Pullback (example) SYNTH-demo 4h

**Verdict: ITERATE** · spec `strategies/examples/ema-pullback.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261205-132423-ema-pullback-example-SYNTH-demo.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 109 | 71 | 38 | 109 |
| Win rate % | 34.86 | 30.99 | 42.11 | 34.86 |
| Avg win (R) | 1.83 | 1.90 | 1.74 | 1.74 |
| Avg loss (R) | -0.77 | -0.75 | -0.83 | -0.86 |
| Expectancy (R) | 0.14 | 0.07 | 0.25 | 0.05 |
| Profit factor | 1.26 | 1.13 | 1.53 | 1.07 |
| Return % | 14.90 | 4.79 | 9.65 | 4.30 |
| CAGR % | 10.67 | 5.00 | 25.13 | 3.12 |
| Max drawdown % | -9.69 | -9.69 | -9.60 | -14.15 |
| Sharpe | 1.01 | 0.54 | 1.97 | 0.34 |
| Sortino | 0.86 | 0.42 | 1.96 | 0.29 |
| VaR 95%, one bar % | 0.32 | 0.31 | 0.35 | 0.33 |
| Expected shortfall 97.5%, one bar % | 0.80 | 0.79 | 0.81 | 0.82 |
| Longest time under water (days) | 289.67 | 233.17 | 66.33 | 383.17 |
| Worst 5% of trades, mean (R) | -1.13 | -1.13 | -1.14 | -1.26 |
| Exposure % | 38.07 | 34.81 | 45.67 | 38.10 |
| Avg bars held | 10.48 | 10.30 | 10.82 | 10.49 |
| Longest losing streak | 11 | 10 | 11 | 11 |

Out-of-sample starts **2021-12-17 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 38 | ❌ |
| min_profit_factor | 1.30 | 1.53 | ✅ |
| max_drawdown_pct | 25 | 9.60 | ✅ |
| min_expectancy_r | 0.15 | 0.25 | ✅ |
| min_oos_to_is_ratio | 0.50 | 3.41 | ✅ |
| must_survive_2x_costs | True | 0.05 | ✅ |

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

Trades: `data/results/20261205-132423-ema-pullback-example-SYNTH-demo-4h-trades.csv`

## What we learned

- 

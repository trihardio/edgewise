---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2020-01-01 → 2026-11-24
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 EMA Pullback (example) BINANCE-BTCUSDT 4h

**Verdict: REJECT** · spec `strategies/examples/ema-pullback.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-053234-ema-pullback-example-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 538 | 360 | 178 | 538 |
| Win rate % | 30.11 | 30.28 | 29.78 | 29.74 |
| Avg win (R) | 1.76 | 1.75 | 1.76 | 1.67 |
| Avg loss (R) | -0.85 | -0.82 | -0.92 | -0.96 |
| Expectancy (R) | -0.07 | -0.04 | -0.13 | -0.18 |
| Profit factor | 0.88 | 0.92 | 0.81 | 0.74 |
| Return % | -32.83 | -14.94 | -21.03 | -62.69 |
| CAGR % | -5.60 | -3.29 | -10.77 | -13.31 |
| Max drawdown % | -35.46 | -24.55 | -25.17 | -64.05 |
| Sharpe | -0.45 | -0.25 | -0.90 | -1.20 |
| Sortino | -0.42 | -0.23 | -0.82 | -1.08 |
| Exposure % | 39.23 | 39.00 | 39.76 | 39.11 |
| Avg bars held | 11.02 | 11.46 | 10.13 | 10.99 |
| Longest losing streak | 14 | 14 | 9 | 14 |

Out-of-sample starts **2024-10-29 12:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 178 | ✅ |
| min_profit_factor | 1.30 | 0.81 | ❌ |
| max_drawdown_pct | 25 | 25.20 | ❌ |
| min_expectancy_r | 0.15 | -0.13 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.18 | ❌ |

## Exits

exit_rule: 191, stop: 190, target: 146, time_stop: 10, end_of_data: 1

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

Trades: `data/results/20261124-053234-ema-pullback-example-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

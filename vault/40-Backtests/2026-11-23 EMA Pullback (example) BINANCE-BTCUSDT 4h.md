---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2021-01-01 → 2026-11-23
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 EMA Pullback (example) BINANCE-BTCUSDT 4h

**Verdict: REJECT** · spec `strategies/examples/ema-pullback.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-172128-ema-pullback-example-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 467 | 313 | 154 | 467 |
| Win rate % | 30.84 | 31.63 | 29.22 | 30.41 |
| Avg win (R) | 1.74 | 1.71 | 1.81 | 1.65 |
| Avg loss (R) | -0.86 | -0.82 | -0.94 | -0.97 |
| Expectancy (R) | -0.06 | -0.02 | -0.14 | -0.17 |
| Profit factor | 0.90 | 0.95 | 0.80 | 0.76 |
| Return % | -26.89 | -8.86 | -19.78 | -56.39 |
| CAGR % | -5.17 | -2.22 | -11.71 | -13.12 |
| Max drawdown % | -33.96 | -22.80 | -24.02 | -59.64 |
| Sharpe | -0.41 | -0.14 | -0.98 | -1.16 |
| Sortino | -0.38 | -0.14 | -0.88 | -1.05 |
| Exposure % | 39.78 | 40.43 | 38.26 | 39.64 |
| Avg bars held | 11.00 | 11.68 | 9.63 | 10.96 |
| Longest losing streak | 12 | 12 | 9 | 12 |

Out-of-sample starts **2025-02-15 20:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 154 | ✅ |
| min_profit_factor | 1.30 | 0.80 | ❌ |
| max_drawdown_pct | 25 | 24.00 | ✅ |
| min_expectancy_r | 0.15 | -0.14 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.17 | ❌ |

## Exits

stop: 166, exit_rule: 163, target: 129, time_stop: 9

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

Trades: `data/results/20261123-172128-ema-pullback-example-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

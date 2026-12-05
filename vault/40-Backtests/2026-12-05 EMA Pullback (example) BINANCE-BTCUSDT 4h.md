---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2023-01-01 → 2026-12-05
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-05
---
# 2026-12-05 EMA Pullback (example) BINANCE-BTCUSDT 4h

**Verdict: REJECT** · spec `strategies/examples/ema-pullback.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261205-132427-ema-pullback-example-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 311 | 210 | 101 | 311 |
| Win rate % | 30.23 | 32.38 | 25.74 | 29.90 |
| Avg win (R) | 1.77 | 1.77 | 1.76 | 1.63 |
| Avg loss (R) | -0.92 | -0.92 | -0.94 | -1.06 |
| Expectancy (R) | -0.11 | -0.05 | -0.25 | -0.26 |
| Profit factor | 0.82 | 0.91 | 0.65 | 0.65 |
| Return % | -30.47 | -10.17 | -22.60 | -55.86 |
| CAGR % | -8.83 | -3.82 | -19.53 | -18.79 |
| Max drawdown % | -32.36 | -16.76 | -25.65 | -56.93 |
| Sharpe | -0.74 | -0.28 | -1.78 | -1.72 |
| Sortino | -0.66 | -0.25 | -1.62 | -1.49 |
| VaR 95%, one bar % | 0.35 | 0.34 | 0.38 | 0.37 |
| Expected shortfall 97.5%, one bar % | 0.87 | 0.85 | 0.91 | 0.92 |
| Longest time under water (days) | 1,383.33 | 952.83 | 414.33 | 1,383.33 |
| Worst 5% of trades, mean (R) | -1.22 | -1.24 | -1.18 | -1.45 |
| Exposure % | 39.22 | 38.82 | 40.15 | 39.02 |
| Avg bars held | 10.86 | 11.14 | 10.27 | 10.80 |
| Longest losing streak | 12 | 12 | 9 | 12 |

Out-of-sample starts **2025-10-01 04:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 101 | ✅ |
| min_profit_factor | 1.30 | 0.65 | ❌ |
| max_drawdown_pct | 25 | 25.70 | ❌ |
| min_expectancy_r | 0.15 | -0.25 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.26 | ❌ |

## Exits

stop: 123, exit_rule: 96, target: 88, time_stop: 4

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

Trades: `data/results/20261205-132427-ema-pullback-example-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

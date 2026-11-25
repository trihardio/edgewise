---
type: backtest
strategy: "[[BTC Vol Squeeze Breakout]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2021-01-01 → 2026-11-24
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 BTC Vol Squeeze Breakout BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/btc-vol-squeeze-breakout.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-053917-btc-vol-squeeze-breakout-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 421 | 289 | 132 | 423 |
| Win rate % | 28.50 | 31.83 | 21.21 | 25.77 |
| Avg win (R) | 3.04 | 2.75 | 3.98 | 3.13 |
| Avg loss (R) | -0.99 | -0.96 | -1.04 | -1.11 |
| Expectancy (R) | 0.16 | 0.22 | 0.03 | -0.02 |
| Profit factor | 1.14 | 1.27 | 0.96 | 0.95 |
| Return % | 61.61 | 68.93 | -4.33 | -17.98 |
| CAGR % | 8.48 | 13.54 | -2.47 | -3.31 |
| Max drawdown % | -22.82 | -22.82 | -21.66 | -43.85 |
| Sharpe | 0.54 | 0.80 | -0.04 | -0.09 |
| Sortino | 0.46 | 0.70 | -0.03 | -0.08 |
| Exposure % | 36.73 | 38.08 | 33.57 | 36.66 |
| Avg bars held | 45.07 | 47.65 | 39.42 | 44.77 |
| Longest losing streak | 17 | 9 | 17 | 17 |

Out-of-sample starts **2025-02-16 10:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 132 | ✅ |
| min_profit_factor | 1.30 | 0.96 | ❌ |
| max_drawdown_pct | 25 | 21.70 | ✅ |
| min_expectancy_r | 0.15 | 0.03 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.13 | ❌ |
| must_survive_2x_costs | True | -0.02 | ❌ |

## Exits

exit_rule: 213, stop: 208

## Rules tested

```yaml
long:
  - compressed
  - close > box_hi
  - prev(close, 1) <= prev(box_hi, 1)
  - close > trend
  confluences (min 0.0): TTM squeeze recent, Volume expansion
short:
  - compressed
  - close < box_lo
  - prev(close, 1) >= prev(box_lo, 1)
  - close < trend
  confluences (min 0.0): TTM squeeze recent, Volume expansion
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'none'}, 'time_stop_bars': None, 'exit_when': 'close < box_lo', 'exit_short_when': 'close > box_hi'}
```

Trades: `data/results/20261124-053917-btc-vol-squeeze-breakout-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

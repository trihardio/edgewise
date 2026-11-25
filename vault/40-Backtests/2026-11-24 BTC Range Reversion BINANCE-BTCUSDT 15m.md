---
type: backtest
strategy: "[[BTC Range Reversion]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 15m
period: 2021-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 BTC Range Reversion BINANCE-BTCUSDT 15m

**Verdict: ITERATE** · spec `strategies/btc-range-reversion.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-071036-btc-range-reversion-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 284 | 252 | 32 | 284 |
| Win rate % | 55.63 | 55.95 | 53.12 | 45.42 |
| Avg win (R) | 0.47 | 0.49 | 0.37 | 0.39 |
| Avg loss (R) | -0.95 | -0.96 | -0.88 | -0.93 |
| Expectancy (R) | -0.16 | -0.15 | -0.21 | -0.33 |
| Profit factor | 0.64 | 0.65 | 0.50 | 0.36 |
| Return % | -34.79 | -31.00 | -5.49 | -59.85 |
| CAGR % | -6.99 | -8.60 | -3.14 | -14.34 |
| Max drawdown % | -37.59 | -32.43 | -8.97 | -60.60 |
| Sharpe | -1.24 | -1.34 | -1.06 | -2.54 |
| Sortino | -0.19 | -0.23 | -0.11 | -0.39 |
| Exposure % | 1.25 | 1.56 | 0.54 | 1.25 |
| Avg bars held | 9.10 | 8.93 | 10.44 | 9.07 |
| Longest losing streak | 4 | 4 | 4 | 9 |

Out-of-sample starts **2025-02-16 12:30:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 32 | ❌ |
| min_profit_factor | 1.30 | 0.50 | ❌ |
| max_drawdown_pct | 25 | 9.00 | ✅ |
| min_expectancy_r | 0.15 | -0.21 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.33 | ❌ |

## Exits

exit_rule: 184, stop: 97, time_stop: 3

## Rules tested

```yaml
long:
  - prev(close, 1) < prev(lo_band, 1)
  - close > lo_band
  - ranging
  - room_long
  confluences (min 0.0): RSI oversold recent, Below daily VWAP
short:
  - prev(close, 1) > prev(hi_band, 1)
  - close < hi_band
  - ranging
  - room_short
  confluences (min 0.0): RSI overbought recent, Above daily VWAP
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 2.0}, 'target': {'type': 'none'}, 'time_stop_bars': 24, 'exit_when': 'close >= mid', 'exit_short_when': 'close <= mid'}
```

Trades: `data/results/20261124-071036-btc-range-reversion-BINANCE-BTCUSDT-15m-trades.csv`

## What we learned

- 

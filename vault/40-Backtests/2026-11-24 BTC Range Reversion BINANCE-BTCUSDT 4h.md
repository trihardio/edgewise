---
type: backtest
strategy: "[[BTC Range Reversion]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2021-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 BTC Range Reversion BINANCE-BTCUSDT 4h

**Verdict: ITERATE** · spec `strategies/btc-range-reversion.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-070938-btc-range-reversion-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 123 | 89 | 34 | 123 |
| Win rate % | 56.91 | 57.30 | 55.88 | 56.10 |
| Avg win (R) | 0.62 | 0.64 | 0.59 | 0.55 |
| Avg loss (R) | -1.02 | -0.99 | -1.10 | -1.07 |
| Expectancy (R) | -0.08 | -0.06 | -0.16 | -0.17 |
| Profit factor | 0.80 | 0.86 | 0.68 | 0.65 |
| Return % | -10.24 | -5.23 | -5.28 | -18.76 |
| CAGR % | -1.81 | -1.29 | -3.02 | -3.46 |
| Max drawdown % | -11.81 | -7.81 | -10.36 | -19.92 |
| Sharpe | -0.46 | -0.31 | -0.86 | -0.88 |
| Sortino | -0.16 | -0.11 | -0.28 | -0.30 |
| Exposure % | 6.72 | 7.19 | 5.62 | 6.66 |
| Avg bars held | 7.06 | 7.30 | 6.41 | 6.99 |
| Longest losing streak | 5 | 5 | 4 | 5 |

Out-of-sample starts **2025-02-16 08:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 34 | ❌ |
| min_profit_factor | 1.30 | 0.68 | ❌ |
| max_drawdown_pct | 25 | 10.40 | ✅ |
| min_expectancy_r | 0.15 | -0.16 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.17 | ❌ |

## Exits

exit_rule: 73, stop: 49, time_stop: 1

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

Trades: `data/results/20261124-070938-btc-range-reversion-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

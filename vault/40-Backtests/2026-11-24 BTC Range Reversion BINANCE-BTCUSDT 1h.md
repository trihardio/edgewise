---
type: backtest
strategy: "[[BTC Range Reversion]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2025-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 BTC Range Reversion BINANCE-BTCUSDT 1h

**Verdict: ITERATE** · spec `strategies/btc-range-reversion.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-185932-btc-range-reversion-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 68 | 54 | 14 | 68 |
| Win rate % | 55.88 | 59.26 | 42.86 | 45.59 |
| Avg win (R) | 0.50 | 0.47 | 0.66 | 0.41 |
| Avg loss (R) | -1.08 | -1.04 | -1.18 | -1.03 |
| Expectancy (R) | -0.20 | -0.15 | -0.39 | -0.38 |
| Profit factor | 0.57 | 0.64 | 0.38 | 0.32 |
| Return % | -13.03 | -7.89 | -5.57 | -22.65 |
| CAGR % | -7.09 | -6.00 | -9.58 | -12.66 |
| Max drawdown % | -14.13 | -8.04 | -6.62 | -23.46 |
| Sharpe | -1.46 | -1.18 | -2.22 | -2.56 |
| Sortino | -0.40 | -0.37 | -0.44 | -0.69 |
| Exposure % | 3.57 | 4.16 | 2.20 | 3.55 |
| Avg bars held | 8.74 | 8.96 | 7.86 | 8.68 |
| Longest losing streak | 3 | 3 | 3 | 6 |

Out-of-sample starts **2026-04-30 22:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 14 | ❌ |
| min_profit_factor | 1.30 | 0.38 | ❌ |
| max_drawdown_pct | 25 | 6.60 | ✅ |
| min_expectancy_r | 0.15 | -0.39 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.38 | ❌ |

## Exits

exit_rule: 41, stop: 27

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

Trades: `data/results/20261124-185932-btc-range-reversion-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

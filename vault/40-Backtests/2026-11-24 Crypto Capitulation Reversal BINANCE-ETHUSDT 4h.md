---
type: backtest
strategy: "[[Crypto Capitulation Reversal]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 4h
period: 2021-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Crypto Capitulation Reversal BINANCE-ETHUSDT 4h

**Verdict: ITERATE** · spec `strategies/crypto-capitulation-reversal.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-191458-crypto-capitulation-reversal-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 14 | 12 | 2 | 14 |
| Win rate % | 57.14 | 50.00 | 100.00 | 57.14 |
| Avg win (R) | 0.99 | 1.25 | 0.21 | 0.93 |
| Avg loss (R) | -0.77 | -0.77 | 0.00 | -0.80 |
| Expectancy (R) | 0.23 | 0.24 | 0.21 | 0.19 |
| Profit factor | 1.70 | 1.61 | ∞ | 1.53 |
| Return % | 3.25 | 2.81 | 0.43 | 2.55 |
| CAGR % | 0.54 | 0.67 | 0.24 | 0.43 |
| Max drawdown % | -3.59 | -3.59 | -0.75 | -3.71 |
| Sharpe | 0.39 | 0.42 | 0.45 | 0.31 |
| Sortino | 0.06 | 0.07 | 0.05 | 0.05 |
| Exposure % | 1.00 | 1.14 | 0.67 | 1.00 |
| Avg bars held | 9.21 | 8.58 | 13.00 | 9.21 |
| Longest losing streak | 4 | 4 | 0 | 4 |

Out-of-sample starts **2025-02-16 16:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2 | ❌ |
| min_profit_factor | 1.30 | ∞ | ✅ |
| max_drawdown_pct | 25 | 0.70 | ✅ |
| min_expectancy_r | 0.15 | 0.21 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.90 | ✅ |
| must_survive_2x_costs | True | 0.19 | ✅ |

## Exits

time_stop: 7, stop: 4, exit_rule: 3

## Rules tested

```yaml
long:
  - zscore(close, 50) < -2.5
  - rvol(20) > 3
  - close_loc > 0.5
  confluences (min 0.0): RSI 14 below 25
exit: {'stop': {'type': 'expr', 'value': 'close - low + 0.2 * atr(14)'}, 'target': {'type': 'none'}, 'time_stop_bars': 12, 'exit_when': 'close >= mid'}
```

Trades: `data/results/20261124-191458-crypto-capitulation-reversal-BINANCE-ETHUSDT-4h-trades.csv`

## What we learned

- 

---
type: backtest
strategy: "[[Crypto Capitulation Reversal]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2021-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Crypto Capitulation Reversal BINANCE-BTCUSDT 4h

**Verdict: ITERATE** · spec `strategies/crypto-capitulation-reversal.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-191453-crypto-capitulation-reversal-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 7 | 4 | 3 | 7 |
| Win rate % | 28.57 | 25.00 | 33.33 | 28.57 |
| Avg win (R) | 0.58 | 1.00 | 0.17 | 0.56 |
| Avg loss (R) | -0.69 | -0.41 | -1.10 | -0.75 |
| Expectancy (R) | -0.32 | -0.06 | -0.68 | -0.38 |
| Profit factor | 0.34 | 0.81 | 0.08 | 0.29 |
| Return % | -2.25 | -0.24 | -2.02 | -2.65 |
| CAGR % | -0.39 | -0.06 | -1.15 | -0.45 |
| Max drawdown % | -2.87 | -1.61 | -2.87 | -2.93 |
| Sharpe | -0.27 | -0.06 | -0.50 | -0.31 |
| Sortino | -0.02 | -0.01 | -0.03 | -0.02 |
| Exposure % | 0.54 | 0.56 | 0.49 | 0.54 |
| Avg bars held | 10.00 | 12.75 | 6.33 | 10.00 |
| Longest losing streak | 3 | 3 | 1 | 3 |

Out-of-sample starts **2025-02-16 16:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 3 | ❌ |
| min_profit_factor | 1.30 | 0.08 | ❌ |
| max_drawdown_pct | 25 | 2.90 | ✅ |
| min_expectancy_r | 0.15 | -0.68 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.38 | ❌ |

## Exits

time_stop: 4, stop: 2, exit_rule: 1

## Rules tested

```yaml
long:
  - zscore(close, 50) < -2.5
  - rvol(20) > 3
  - close_loc > 0.5
  confluences (min 0.0): RSI 14 below 25
exit: {'stop': {'type': 'expr', 'value': 'close - low + 0.2 * atr(14)'}, 'target': {'type': 'none'}, 'time_stop_bars': 12, 'exit_when': 'close >= mid'}
```

Trades: `data/results/20261124-191453-crypto-capitulation-reversal-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

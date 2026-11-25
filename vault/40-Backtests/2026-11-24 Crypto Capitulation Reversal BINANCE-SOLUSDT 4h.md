---
type: backtest
strategy: "[[Crypto Capitulation Reversal]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 4h
period: 2021-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Crypto Capitulation Reversal BINANCE-SOLUSDT 4h

**Verdict: ITERATE** · spec `strategies/crypto-capitulation-reversal.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-191507-crypto-capitulation-reversal-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 8 | 6 | 2 | 8 |
| Win rate % | 50.00 | 50.00 | 50.00 | 50.00 |
| Avg win (R) | 0.40 | 0.41 | 0.38 | 0.37 |
| Avg loss (R) | -1.04 | -1.03 | -1.07 | -1.08 |
| Expectancy (R) | -0.32 | -0.31 | -0.34 | -0.35 |
| Profit factor | 0.38 | 0.39 | 0.36 | 0.34 |
| Return % | -2.55 | -1.88 | -0.69 | -2.81 |
| CAGR % | -0.44 | -0.46 | -0.39 | -0.48 |
| Max drawdown % | -3.28 | -3.28 | -1.15 | -3.39 |
| Sharpe | -0.42 | -0.41 | -0.43 | -0.46 |
| Sortino | -0.04 | -0.05 | -0.04 | -0.05 |
| Exposure % | 0.57 | 0.59 | 0.54 | 0.57 |
| Avg bars held | 9.25 | 8.83 | 10.50 | 9.25 |
| Longest losing streak | 3 | 3 | 1 | 3 |

Out-of-sample starts **2025-02-16 16:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2 | ❌ |
| min_profit_factor | 1.30 | 0.36 | ❌ |
| max_drawdown_pct | 25 | 1.10 | ✅ |
| min_expectancy_r | 0.15 | -0.34 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.35 | ❌ |

## Exits

stop: 4, exit_rule: 3, time_stop: 1

## Rules tested

```yaml
long:
  - zscore(close, 50) < -2.5
  - rvol(20) > 3
  - close_loc > 0.5
  confluences (min 0.0): RSI 14 below 25
exit: {'stop': {'type': 'expr', 'value': 'close - low + 0.2 * atr(14)'}, 'target': {'type': 'none'}, 'time_stop_bars': 12, 'exit_when': 'close >= mid'}
```

Trades: `data/results/20261124-191507-crypto-capitulation-reversal-BINANCE-SOLUSDT-4h-trades.csv`

## What we learned

- 

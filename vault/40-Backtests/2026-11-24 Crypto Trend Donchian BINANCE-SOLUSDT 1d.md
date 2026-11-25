---
type: backtest
strategy: "[[Crypto Trend Donchian]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 1d
period: 2020-08-11 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Crypto Trend Donchian BINANCE-SOLUSDT 1d

**Verdict: ITERATE** · spec `strategies/crypto-trend-donchian.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-191448-crypto-trend-donchian-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 26 | 19 | 7 | 26 |
| Win rate % | 42.31 | 42.11 | 42.86 | 42.31 |
| Avg win (R) | 4.60 | 6.06 | 0.73 | 4.58 |
| Avg loss (R) | -0.61 | -0.61 | -0.62 | -0.62 |
| Expectancy (R) | 1.60 | 2.20 | -0.04 | 1.58 |
| Profit factor | 4.81 | 6.44 | 0.87 | 4.68 |
| Return % | 47.28 | 47.74 | -0.31 | 46.68 |
| CAGR % | 6.35 | 9.27 | -0.17 | 6.28 |
| Max drawdown % | -10.25 | -10.25 | -2.54 | -10.34 |
| Sharpe | 0.93 | 1.14 | -0.05 | 0.92 |
| Sortino | 0.77 | 1.01 | -0.04 | 0.76 |
| Exposure % | 32.74 | 37.15 | 22.46 | 32.74 |
| Avg bars held | 28.92 | 31.42 | 22.14 | 28.92 |
| Longest losing streak | 6 | 6 | 3 | 6 |

Out-of-sample starts **2025-01-04 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 7 | ❌ |
| min_profit_factor | 1.30 | 0.87 | ❌ |
| max_drawdown_pct | 25 | 2.50 | ✅ |
| min_expectancy_r | 0.15 | -0.04 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.02 | ❌ |
| must_survive_2x_costs | True | 1.58 | ✅ |

## Exits

exit_rule: 21, stop: 5

## Rules tested

```yaml
long:
  - close > hi20
  - close > ema100
  confluences (min 0.0): Trend strength (ADX 14 > 20)
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'none'}, 'exit_when': 'close < lo10'}
```

Trades: `data/results/20261124-191448-crypto-trend-donchian-BINANCE-SOLUSDT-1d-trades.csv`

## What we learned

- 

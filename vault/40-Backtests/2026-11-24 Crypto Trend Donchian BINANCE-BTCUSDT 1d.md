---
type: backtest
strategy: "[[Crypto Trend Donchian]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1d
period: 2019-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Crypto Trend Donchian BINANCE-BTCUSDT 1d

**Verdict: ITERATE** · spec `strategies/crypto-trend-donchian.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-191439-crypto-trend-donchian-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 35 | 22 | 13 | 35 |
| Win rate % | 51.43 | 59.09 | 38.46 | 51.43 |
| Avg win (R) | 3.83 | 4.74 | 1.46 | 3.80 |
| Avg loss (R) | -0.68 | -0.65 | -0.72 | -0.71 |
| Expectancy (R) | 1.64 | 2.53 | 0.12 | 1.61 |
| Profit factor | 4.59 | 8.39 | 1.24 | 4.41 |
| Return % | 64.22 | 61.96 | 1.40 | 62.81 |
| CAGR % | 6.48 | 9.11 | 0.59 | 6.36 |
| Max drawdown % | -8.68 | -8.68 | -4.92 | -8.68 |
| Sharpe | 0.98 | 1.18 | 0.20 | 0.96 |
| Sortino | 0.86 | 1.04 | 0.18 | 0.84 |
| Exposure % | 40.00 | 41.31 | 36.95 | 40.00 |
| Avg bars held | 32.97 | 37.91 | 24.62 | 32.97 |
| Longest losing streak | 4 | 3 | 4 | 4 |

Out-of-sample starts **2024-07-12 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 13 | ❌ |
| min_profit_factor | 1.30 | 1.24 | ❌ |
| max_drawdown_pct | 25 | 4.90 | ✅ |
| min_expectancy_r | 0.15 | 0.12 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.05 | ❌ |
| must_survive_2x_costs | True | 1.61 | ✅ |

## Exits

exit_rule: 29, stop: 6

## Rules tested

```yaml
long:
  - close > hi20
  - close > ema100
  confluences (min 0.0): Trend strength (ADX 14 > 20)
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'none'}, 'exit_when': 'close < lo10'}
```

Trades: `data/results/20261124-191439-crypto-trend-donchian-BINANCE-BTCUSDT-1d-trades.csv`

## What we learned

- 

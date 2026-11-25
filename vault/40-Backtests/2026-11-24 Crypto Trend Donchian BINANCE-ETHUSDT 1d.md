---
type: backtest
strategy: "[[Crypto Trend Donchian]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 1d
period: 2019-01-01 → 2026-11-24
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 Crypto Trend Donchian BINANCE-ETHUSDT 1d

**Verdict: ITERATE** · spec `strategies/crypto-trend-donchian.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-191445-crypto-trend-donchian-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 35 | 24 | 11 | 35 |
| Win rate % | 51.43 | 54.17 | 45.45 | 45.71 |
| Avg win (R) | 2.57 | 3.19 | 0.96 | 2.87 |
| Avg loss (R) | -0.81 | -0.77 | -0.86 | -0.74 |
| Expectancy (R) | 0.93 | 1.37 | -0.03 | 0.91 |
| Profit factor | 2.96 | 4.29 | 0.92 | 2.88 |
| Return % | 35.16 | 35.72 | -0.42 | 34.26 |
| CAGR % | 3.89 | 5.68 | -0.18 | 3.80 |
| Max drawdown % | -7.29 | -7.29 | -3.59 | -7.29 |
| Sharpe | 0.70 | 0.88 | -0.05 | 0.69 |
| Sortino | 0.55 | 0.72 | -0.04 | 0.54 |
| Exposure % | 36.29 | 39.77 | 28.18 | 36.26 |
| Avg bars held | 29.91 | 33.46 | 22.18 | 29.89 |
| Longest losing streak | 4 | 4 | 3 | 4 |

Out-of-sample starts **2024-07-12 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 11 | ❌ |
| min_profit_factor | 1.30 | 0.92 | ❌ |
| max_drawdown_pct | 25 | 3.60 | ✅ |
| min_expectancy_r | 0.15 | -0.03 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.02 | ❌ |
| must_survive_2x_costs | True | 0.91 | ✅ |

## Exits

exit_rule: 25, stop: 10

## Rules tested

```yaml
long:
  - close > hi20
  - close > ema100
  confluences (min 0.0): Trend strength (ADX 14 > 20)
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'none'}, 'exit_when': 'close < lo10'}
```

Trades: `data/results/20261124-191445-crypto-trend-donchian-BINANCE-ETHUSDT-1d-trades.csv`

## What we learned

- 

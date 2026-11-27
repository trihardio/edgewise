---
type: backtest
strategy: "[[SMC SR Flip POI v2]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-11-27
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 SMC SR Flip POI v2 BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/smc-sr-flip-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261127-123548-smc-sr-flip-poi-v2-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 298 | 191 | 107 | 298 |
| Win rate % | 33.89 | 33.51 | 34.58 | 32.55 |
| Avg win (R) | 2.03 | 2.07 | 1.96 | 1.99 |
| Avg loss (R) | -1.08 | -1.06 | -1.11 | -1.18 |
| Expectancy (R) | -0.03 | -0.01 | -0.05 | -0.15 |
| Profit factor | 0.96 | 0.98 | 0.92 | 0.81 |
| Return % | -4.64 | -2.05 | -3.09 | -20.28 |
| CAGR % | -0.96 | -0.60 | -2.12 | -4.51 |
| Max drawdown % | -10.33 | -7.16 | -10.33 | -23.20 |
| Sharpe | -0.13 | -0.07 | -0.30 | -0.71 |
| Sortino | -0.11 | -0.06 | -0.28 | -0.59 |
| Exposure % | 38.16 | 36.36 | 42.37 | 37.85 |
| Avg bars held | 55.05 | 57.38 | 50.91 | 54.61 |
| Longest losing streak | 10 | 10 | 7 | 11 |

Out-of-sample starts **2025-06-08 02:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 107 | ✅ |
| min_profit_factor | 1.30 | 0.92 | ❌ |
| max_drawdown_pct | 25 | 10.30 | ✅ |
| min_expectancy_r | 0.15 | -0.05 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.15 | ❌ |

## Exits

stop: 188, target: 56, time_stop: 54

## Rules tested

```yaml
long:
  - sr_flip_bull(10, 0.15, 2, 30)
  - close > ema200
  - adx(14) > 20
  - highest(cisd_bull(2), 3) > 0
  confluences (min 1.0): Inside a POI, RSI above 50
short:
  - sr_flip_bear(10, 0.15, 2, 30)
  - close < ema200
  - adx(14) > 20
  - highest(cisd_bear(2), 3) > 0
  confluences (min 1.0): Inside a POI, RSI below 50
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 120}
```

Trades: `data/results/20261127-123548-smc-sr-flip-poi-v2-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

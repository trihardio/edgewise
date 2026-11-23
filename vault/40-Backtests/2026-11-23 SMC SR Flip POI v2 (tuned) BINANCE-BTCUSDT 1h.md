---
type: backtest
strategy: "[[SMC SR Flip POI v2 (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 SMC SR Flip POI v2 (tuned) BINANCE-BTCUSDT 1h

**Verdict: ITERATE** · spec `strategies/smc-sr-flip-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-142243-smc-sr-flip-poi-v2-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 151 | 100 | 51 | 151 |
| Win rate % | 42.38 | 44.00 | 39.22 | 40.40 |
| Avg win (R) | 1.46 | 1.46 | 1.46 | 1.42 |
| Avg loss (R) | -0.95 | -0.90 | -1.04 | -1.01 |
| Expectancy (R) | 0.07 | 0.14 | -0.06 | -0.03 |
| Profit factor | 1.12 | 1.26 | 0.90 | 0.94 |
| Return % | 5.19 | 6.84 | -1.54 | -2.63 |
| CAGR % | 1.04 | 1.95 | -1.05 | -0.54 |
| Max drawdown % | -5.08 | -4.09 | -5.08 | -7.27 |
| Sharpe | 0.29 | 0.55 | -0.25 | -0.13 |
| Sortino | 0.20 | 0.37 | -0.17 | -0.08 |
| Exposure % | 23.33 | 23.40 | 23.18 | 23.41 |
| Avg bars held | 66.30 | 70.27 | 58.51 | 66.51 |
| Longest losing streak | 7 | 7 | 5 | 7 |

Out-of-sample starts **2025-06-05 08:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 51 | ❌ |
| min_profit_factor | 1.30 | 0.90 | ❌ |
| max_drawdown_pct | 25 | 5.10 | ✅ |
| min_expectancy_r | 0.15 | -0.06 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.42 | ❌ |
| must_survive_2x_costs | True | -0.03 | ❌ |

## Exits

stop: 72, target: 41, time_stop: 38

## Rules tested

```yaml
long:
  - sr_flip_bull(10, 0.15, 3, 30)
  - close > ema200
  - adx(14) > 15
  - highest(cisd_bull(2), 3) > 0
  confluences (min 1.0): Inside a POI, RSI above 50
short:
  - sr_flip_bear(10, 0.15, 3, 30)
  - close < ema200
  - adx(14) > 15
  - highest(cisd_bear(2), 3) > 0
  confluences (min 1.0): Inside a POI, RSI below 50
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 4.0}, 'target': {'type': 'rr', 'value': 2}, 'time_stop_bars': 120}
```

Trades: `data/results/20261123-142243-smc-sr-flip-poi-v2-tuned-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

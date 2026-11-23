---
type: backtest
strategy: "[[SMC SR Flip POI v2]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2017-08-17 → 2026-11-23
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 SMC SR Flip POI v2 BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/smc-sr-flip-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-153508-smc-sr-flip-poi-v2-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 502 | 317 | 185 | 502 |
| Win rate % | 36.45 | 37.85 | 34.05 | 35.26 |
| Avg win (R) | 2.05 | 2.08 | 1.97 | 1.99 |
| Avg loss (R) | -1.07 | -1.04 | -1.11 | -1.16 |
| Expectancy (R) | 0.07 | 0.14 | -0.06 | -0.05 |
| Profit factor | 1.08 | 1.21 | 0.91 | 0.94 |
| Return % | 17.01 | 24.29 | -5.86 | -12.38 |
| CAGR % | 1.71 | 3.41 | -2.15 | -1.42 |
| Max drawdown % | -10.33 | -7.10 | -10.33 | -23.20 |
| Sharpe | 0.32 | 0.62 | -0.31 | -0.21 |
| Sortino | 0.27 | 0.50 | -0.28 | -0.17 |
| Exposure % | 35.80 | 33.90 | 40.23 | 35.50 |
| Avg bars held | 57.85 | 60.73 | 52.93 | 57.37 |
| Longest losing streak | 10 | 10 | 7 | 11 |

Out-of-sample starts **2024-02-13 14:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 185 | ✅ |
| min_profit_factor | 1.30 | 0.91 | ❌ |
| max_drawdown_pct | 25 | 10.30 | ✅ |
| min_expectancy_r | 0.15 | -0.06 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.41 | ❌ |
| must_survive_2x_costs | True | -0.05 | ❌ |

## Exits

stop: 302, time_stop: 100, target: 100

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

Trades: `data/results/20261123-153508-smc-sr-flip-poi-v2-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

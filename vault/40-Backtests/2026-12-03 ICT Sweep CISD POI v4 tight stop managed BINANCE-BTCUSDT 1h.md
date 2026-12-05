---
type: backtest
strategy: "[[ICT Sweep CISD POI v4 tight stop managed]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v4 tight stop managed BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v4.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043347-ict-sweep-cisd-poi-v4-tight-stop-managed-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 1335 | 936 | 399 | 1374 |
| Win rate % | 45.99 | 46.15 | 45.61 | 36.75 |
| Avg win (R) | 0.71 | 0.72 | 0.67 | 0.56 |
| Avg loss (R) | -1.38 | -1.35 | -1.44 | -1.71 |
| Expectancy (R) | -0.42 | -0.40 | -0.48 | -0.87 |
| Profit factor | 0.56 | 0.57 | 0.51 | 0.29 |
| Return % | -81.94 | -68.98 | -41.79 | -98.01 |
| CAGR % | -29.36 | -28.80 | -30.67 | -54.86 |
| Max drawdown % | -82.16 | -69.24 | -43.14 | -98.02 |
| Sharpe | -4.02 | -3.87 | -4.41 | -8.40 |
| Sortino | -3.13 | -3.05 | -3.32 | -5.69 |
| Exposure % | 38.44 | 38.28 | 38.81 | 37.06 |
| Avg bars held | 12.42 | 12.35 | 12.59 | 11.63 |
| Longest losing streak | 8 | 8 | 8 | 14 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 399 | ✅ |
| min_profit_factor | 1.30 | 0.51 | ❌ |
| max_drawdown_pct | 25 | 43.10 | ❌ |
| min_expectancy_r | 0.15 | -0.48 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.87 | ❌ |

## Exits

stop: 980, target: 157, time_stop: 116, stop_gap: 81, end_of_data: 1

## Rules tested

```yaml
long:
  - swept_l > 0
  - cisd_l > 0
  - poi_bull(3)
  confluences (min 1.0): In discount, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias up
short:
  - swept_h > 0
  - cisd_h > 0
  - poi_bear(3)
  confluences (min 1.0): In premium, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 4) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 4) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261203-043347-ict-sweep-cisd-poi-v4-tight-stop-managed-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

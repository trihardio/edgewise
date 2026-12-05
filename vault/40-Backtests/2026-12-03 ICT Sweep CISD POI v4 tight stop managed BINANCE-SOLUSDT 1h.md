---
type: backtest
strategy: "[[ICT Sweep CISD POI v4 tight stop managed]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v4 tight stop managed BINANCE-SOLUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v4.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043345-ict-sweep-cisd-poi-v4-tight-stop-managed-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 1258 | 864 | 394 | 1283 |
| Win rate % | 45.79 | 48.38 | 40.10 | 43.88 |
| Avg win (R) | 0.90 | 0.92 | 0.87 | 0.73 |
| Avg loss (R) | -1.19 | -1.15 | -1.25 | -1.38 |
| Expectancy (R) | -0.23 | -0.15 | -0.40 | -0.45 |
| Profit factor | 0.71 | 0.77 | 0.53 | 0.50 |
| Return % | -69.68 | -41.91 | -47.79 | -91.60 |
| CAGR % | -21.52 | -14.57 | -35.63 | -39.53 |
| Max drawdown % | -69.87 | -44.18 | -48.36 | -91.65 |
| Sharpe | -2.74 | -1.79 | -4.84 | -5.40 |
| Sortino | -2.07 | -1.39 | -3.51 | -3.70 |
| Exposure % | 37.02 | 35.93 | 39.58 | 36.29 |
| Avg bars held | 12.69 | 12.56 | 12.98 | 12.20 |
| Longest losing streak | 13 | 13 | 8 | 13 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 394 | ✅ |
| min_profit_factor | 1.30 | 0.53 | ❌ |
| max_drawdown_pct | 25 | 48.40 | ❌ |
| min_expectancy_r | 0.15 | -0.40 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.45 | ❌ |

## Exits

stop: 936, target: 177, time_stop: 110, stop_gap: 34, end_of_data: 1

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

Trades: `data/results/20261203-043345-ict-sweep-cisd-poi-v4-tight-stop-managed-BINANCE-SOLUSDT-1h-trades.csv`

## What we learned

- 

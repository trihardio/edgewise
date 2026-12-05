---
type: backtest
strategy: "[[ICT Sweep CISD POI v2 managed]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v2 managed BINANCE-SOLUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043342-ict-sweep-cisd-poi-v2-managed-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 961 | 652 | 309 | 975 |
| Win rate % | 47.14 | 49.08 | 43.04 | 45.64 |
| Avg win (R) | 0.89 | 0.91 | 0.85 | 0.79 |
| Avg loss (R) | -1.04 | -1.03 | -1.07 | -1.16 |
| Expectancy (R) | -0.13 | -0.08 | -0.24 | -0.27 |
| Profit factor | 0.78 | 0.85 | 0.61 | 0.61 |
| Return % | -45.36 | -21.69 | -30.22 | -70.90 |
| CAGR % | -11.55 | -6.84 | -21.64 | -22.18 |
| Max drawdown % | -46.15 | -23.49 | -30.73 | -71.19 |
| Sharpe | -1.68 | -0.99 | -3.19 | -3.37 |
| Sortino | -1.45 | -0.87 | -2.66 | -2.71 |
| Exposure % | 45.52 | 44.81 | 47.20 | 45.20 |
| Avg bars held | 20.43 | 20.76 | 19.74 | 19.99 |
| Longest losing streak | 8 | 8 | 8 | 9 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 309 | ✅ |
| min_profit_factor | 1.30 | 0.61 | ❌ |
| max_drawdown_pct | 25 | 30.70 | ❌ |
| min_expectancy_r | 0.15 | -0.24 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.27 | ❌ |

## Exits

stop: 624, time_stop: 180, target: 145, stop_gap: 12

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
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261203-043342-ict-sweep-cisd-poi-v2-managed-BINANCE-SOLUSDT-1h-trades.csv`

## What we learned

- 

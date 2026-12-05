---
type: backtest
strategy: "[[ICT Sweep CISD POI v5 selective managed]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v5 selective managed BINANCE-ETHUSDT 1h

**Verdict: ITERATE** · spec `strategies/ict-sweep-cisd-poi-v5.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043535-ict-sweep-cisd-poi-v5-selective-managed-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 159 | 103 | 56 | 158 |
| Win rate % | 38.99 | 33.98 | 48.21 | 32.28 |
| Avg win (R) | 0.72 | 0.83 | 0.59 | 0.68 |
| Avg loss (R) | -1.29 | -1.29 | -1.30 | -1.54 |
| Expectancy (R) | -0.51 | -0.57 | -0.39 | -0.83 |
| Profit factor | 0.40 | 0.39 | 0.44 | 0.25 |
| Return % | -28.61 | -21.59 | -8.95 | -41.38 |
| CAGR % | -6.62 | -6.82 | -6.15 | -10.28 |
| Max drawdown % | -31.75 | -24.05 | -10.55 | -42.74 |
| Sharpe | -2.25 | -2.39 | -1.97 | -3.25 |
| Sortino | -0.50 | -0.52 | -0.46 | -0.66 |
| Exposure % | 3.29 | 3.29 | 3.28 | 3.17 |
| Avg bars held | 8.91 | 9.63 | 7.59 | 8.65 |
| Longest losing streak | 11 | 11 | 5 | 13 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 56 | ❌ |
| min_profit_factor | 1.30 | 0.44 | ❌ |
| max_drawdown_pct | 25 | 10.60 | ✅ |
| min_expectancy_r | 0.15 | -0.39 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.83 | ❌ |

## Exits

stop: 126, target: 19, time_stop: 7, stop_gap: 7

## Rules tested

```yaml
long:
  - swept_l > 0
  - cisd_l > 0
  - poi_bull(3)
  confluences (min 3.0): In discount, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias up
short:
  - swept_h > 0
  - cisd_h > 0
  - poi_bear(3)
  confluences (min 3.0): In premium, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261203-043535-ict-sweep-cisd-poi-v5-selective-managed-BINANCE-ETHUSDT-1h-trades.csv`

## What we learned

- 

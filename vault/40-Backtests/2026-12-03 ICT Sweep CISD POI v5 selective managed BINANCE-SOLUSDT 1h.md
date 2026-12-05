---
type: backtest
strategy: "[[ICT Sweep CISD POI v5 selective managed]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v5 selective managed BINANCE-SOLUSDT 1h

**Verdict: ITERATE** · spec `strategies/ict-sweep-cisd-poi-v5.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043535-ict-sweep-cisd-poi-v5-selective-managed-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 163 | 110 | 53 | 163 |
| Win rate % | 43.56 | 43.64 | 43.40 | 38.04 |
| Avg win (R) | 0.85 | 0.90 | 0.75 | 0.72 |
| Avg loss (R) | -1.18 | -1.18 | -1.16 | -1.33 |
| Expectancy (R) | -0.29 | -0.27 | -0.33 | -0.55 |
| Profit factor | 0.61 | 0.66 | 0.50 | 0.39 |
| Return % | -18.09 | -10.93 | -8.03 | -31.07 |
| CAGR % | -3.97 | -3.30 | -5.51 | -7.28 |
| Max drawdown % | -22.14 | -13.44 | -10.71 | -31.65 |
| Sharpe | -1.32 | -1.15 | -1.69 | -2.35 |
| Sortino | -0.32 | -0.27 | -0.44 | -0.53 |
| Exposure % | 4.00 | 3.67 | 4.76 | 3.91 |
| Avg bars held | 10.58 | 10.07 | 11.62 | 10.36 |
| Longest losing streak | 9 | 9 | 6 | 13 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 53 | ❌ |
| min_profit_factor | 1.30 | 0.50 | ❌ |
| max_drawdown_pct | 25 | 10.70 | ✅ |
| min_expectancy_r | 0.15 | -0.33 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.55 | ❌ |

## Exits

stop: 122, target: 28, time_stop: 7, stop_gap: 6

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

Trades: `data/results/20261203-043535-ict-sweep-cisd-poi-v5-selective-managed-BINANCE-SOLUSDT-1h-trades.csv`

## What we learned

- 

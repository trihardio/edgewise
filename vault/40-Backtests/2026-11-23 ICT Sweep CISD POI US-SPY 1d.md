---
type: backtest
strategy: "[[ICT Sweep CISD POI]]"
symbols: [US:SPY]
timeframe: 1d
period: 2021-01-04 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Sweep CISD POI US-SPY 1d

**Verdict: ITERATE** · spec `strategies/ict-sweep-cisd-poi.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-163123-ict-sweep-cisd-poi-US-SPY.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 29 | 17 | 12 | 29 |
| Win rate % | 37.93 | 29.41 | 50.00 | 37.93 |
| Avg win (R) | 1.64 | 1.16 | 2.04 | 1.60 |
| Avg loss (R) | -1.26 | -1.33 | -1.11 | -1.37 |
| Expectancy (R) | -0.16 | -0.60 | 0.46 | -0.24 |
| Profit factor | 0.78 | 0.36 | 1.82 | 0.70 |
| Return % | -2.37 | -5.02 | 2.78 | -3.55 |
| CAGR % | -0.59 | -1.80 | 2.28 | -0.89 |
| Max drawdown % | -5.64 | -5.64 | -2.09 | -6.28 |
| Sharpe | -0.26 | -0.83 | 1.05 | -0.39 |
| Sortino | -0.20 | -0.55 | 1.22 | -0.29 |
| Exposure % | 48.78 | 44.59 | 58.56 | 48.65 |
| Avg bars held | 24.90 | 27.18 | 21.67 | 24.83 |
| Longest losing streak | 6 | 6 | 3 | 6 |

Out-of-sample starts **2025-02-19 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 12 | ❌ |
| min_profit_factor | 1.30 | 1.82 | ✅ |
| max_drawdown_pct | 25 | 2.10 | ✅ |
| min_expectancy_r | 0.15 | 0.47 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.24 | ❌ |

## Exits

stop: 12, stop_gap: 6, time_stop: 6, target: 5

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
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48}
```

Trades: `data/results/20261123-163123-ict-sweep-cisd-poi-US-SPY-1d-trades.csv`

## What we learned

- 

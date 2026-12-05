---
type: backtest
strategy: "[[ICT Sweep CISD POI v5 selective managed]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v5 selective managed BINANCE-BTCUSDT 1h

**Verdict: ITERATE** · spec `strategies/ict-sweep-cisd-poi-v5.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043535-ict-sweep-cisd-poi-v5-selective-managed-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 171 | 112 | 59 | 172 |
| Win rate % | 47.37 | 46.43 | 49.15 | 38.37 |
| Avg win (R) | 0.71 | 0.69 | 0.75 | 0.51 |
| Avg loss (R) | -1.34 | -1.28 | -1.46 | -1.62 |
| Expectancy (R) | -0.37 | -0.37 | -0.37 | -0.80 |
| Profit factor | 0.54 | 0.50 | 0.63 | 0.25 |
| Return % | -20.19 | -15.33 | -5.75 | -39.18 |
| CAGR % | -4.48 | -4.71 | -3.93 | -9.60 |
| Max drawdown % | -22.69 | -16.27 | -8.02 | -40.05 |
| Sharpe | -1.48 | -1.60 | -1.22 | -2.99 |
| Sortino | -0.35 | -0.38 | -0.29 | -0.63 |
| Exposure % | 3.59 | 3.51 | 3.77 | 3.40 |
| Avg bars held | 9.05 | 9.46 | 8.27 | 8.53 |
| Longest losing streak | 6 | 5 | 5 | 7 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 59 | ❌ |
| min_profit_factor | 1.30 | 0.63 | ❌ |
| max_drawdown_pct | 25 | 8.00 | ✅ |
| min_expectancy_r | 0.15 | -0.37 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.80 | ❌ |

## Exits

stop: 121, target: 30, stop_gap: 13, time_stop: 6, end_of_data: 1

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

Trades: `data/results/20261203-043535-ict-sweep-cisd-poi-v5-selective-managed-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

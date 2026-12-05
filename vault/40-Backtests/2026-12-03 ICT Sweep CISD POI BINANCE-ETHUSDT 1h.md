---
type: backtest
strategy: "[[ICT Sweep CISD POI]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI BINANCE-ETHUSDT 1h

**Verdict: REJECT** · spec `data/scratch-baseline/ict-sweep-cisd-poi.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043440-ict-sweep-cisd-poi-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 861 | 594 | 267 | 862 |
| Win rate % | 32.98 | 32.66 | 33.71 | 30.63 |
| Avg win (R) | 1.49 | 1.54 | 1.39 | 1.39 |
| Avg loss (R) | -1.11 | -1.11 | -1.11 | -1.30 |
| Expectancy (R) | -0.25 | -0.25 | -0.27 | -0.48 |
| Profit factor | 0.70 | 0.71 | 0.67 | 0.53 |
| Return % | -60.37 | -45.34 | -27.50 | -82.41 |
| CAGR % | -17.14 | -16.08 | -19.57 | -29.74 |
| Max drawdown % | -61.77 | -47.23 | -30.53 | -82.95 |
| Sharpe | -2.09 | -1.97 | -2.39 | -3.81 |
| Sortino | -1.94 | -1.80 | -2.27 | -3.29 |
| Exposure % | 47.60 | 47.63 | 47.52 | 47.80 |
| Avg bars held | 23.84 | 24.21 | 23.03 | 23.92 |
| Longest losing streak | 12 | 12 | 10 | 16 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 267 | ✅ |
| min_profit_factor | 1.30 | 0.67 | ❌ |
| max_drawdown_pct | 25 | 30.50 | ❌ |
| min_expectancy_r | 0.15 | -0.27 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.48 | ❌ |

## Exits

stop: 489, time_stop: 230, target: 142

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

Trades: `data/results/20261203-043440-ict-sweep-cisd-poi-BINANCE-ETHUSDT-1h-trades.csv`

## What we learned

- 

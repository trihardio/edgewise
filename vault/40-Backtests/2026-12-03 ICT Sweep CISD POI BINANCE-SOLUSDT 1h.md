---
type: backtest
strategy: "[[ICT Sweep CISD POI]]"
symbols: [BINANCE:SOLUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI BINANCE-SOLUSDT 1h

**Verdict: REJECT** · spec `data/scratch-baseline/ict-sweep-cisd-poi.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043440-ict-sweep-cisd-poi-BINANCE-SOLUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 877 | 602 | 275 | 881 |
| Win rate % | 34.32 | 36.21 | 30.18 | 33.37 |
| Avg win (R) | 1.60 | 1.61 | 1.58 | 1.52 |
| Avg loss (R) | -1.03 | -1.03 | -1.03 | -1.15 |
| Expectancy (R) | -0.13 | -0.07 | -0.24 | -0.26 |
| Profit factor | 0.82 | 0.89 | 0.67 | 0.69 |
| Return % | -41.41 | -18.90 | -27.75 | -65.90 |
| CAGR % | -10.29 | -5.89 | -19.77 | -19.63 |
| Max drawdown % | -44.04 | -23.49 | -31.40 | -67.04 |
| Sharpe | -1.19 | -0.66 | -2.34 | -2.38 |
| Sortino | -1.11 | -0.63 | -2.11 | -2.12 |
| Exposure % | 48.15 | 47.75 | 49.07 | 48.09 |
| Avg bars held | 23.68 | 23.96 | 23.06 | 23.54 |
| Longest losing streak | 10 | 10 | 10 | 13 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 275 | ✅ |
| min_profit_factor | 1.30 | 0.67 | ❌ |
| max_drawdown_pct | 25 | 31.40 | ❌ |
| min_expectancy_r | 0.15 | -0.24 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.26 | ❌ |

## Exits

stop: 493, time_stop: 224, target: 159, end_of_data: 1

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

Trades: `data/results/20261203-043440-ict-sweep-cisd-poi-BINANCE-SOLUSDT-1h-trades.csv`

## What we learned

- 

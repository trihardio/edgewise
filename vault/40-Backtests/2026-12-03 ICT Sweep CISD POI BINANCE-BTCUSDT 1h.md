---
type: backtest
strategy: "[[ICT Sweep CISD POI]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `data/scratch-baseline/ict-sweep-cisd-poi.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043440-ict-sweep-cisd-poi-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 936 | 649 | 287 | 938 |
| Win rate % | 33.12 | 31.59 | 36.59 | 31.02 |
| Avg win (R) | 1.57 | 1.61 | 1.50 | 1.42 |
| Avg loss (R) | -1.16 | -1.14 | -1.20 | -1.41 |
| Expectancy (R) | -0.26 | -0.27 | -0.21 | -0.53 |
| Profit factor | 0.69 | 0.67 | 0.77 | 0.48 |
| Return % | -61.74 | -52.61 | -19.27 | -87.24 |
| CAGR % | -17.73 | -19.48 | -13.49 | -34.18 |
| Max drawdown % | -63.80 | -54.18 | -22.84 | -87.38 |
| Sharpe | -2.05 | -2.26 | -1.53 | -4.26 |
| Sortino | -1.89 | -2.10 | -1.42 | -3.65 |
| Exposure % | 49.52 | 48.68 | 51.48 | 49.49 |
| Avg bars held | 22.82 | 22.65 | 23.21 | 22.76 |
| Longest losing streak | 16 | 11 | 16 | 19 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 287 | ✅ |
| min_profit_factor | 1.30 | 0.77 | ❌ |
| max_drawdown_pct | 25 | 22.80 | ✅ |
| min_expectancy_r | 0.15 | -0.21 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.53 | ❌ |

## Exits

stop: 526, time_stop: 228, target: 181, end_of_data: 1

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

Trades: `data/results/20261203-043440-ict-sweep-cisd-poi-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

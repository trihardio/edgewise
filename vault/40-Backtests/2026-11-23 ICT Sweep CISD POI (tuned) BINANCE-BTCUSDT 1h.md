---
type: backtest
strategy: "[[ICT Sweep CISD POI (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-11-23
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Sweep CISD POI (tuned) BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-141227-ict-sweep-cisd-poi-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 860 | 583 | 277 | 862 |
| Win rate % | 42.21 | 42.02 | 42.60 | 39.10 |
| Avg win (R) | 1.00 | 0.99 | 1.00 | 0.92 |
| Avg loss (R) | -0.95 | -0.93 | -1.01 | -1.05 |
| Expectancy (R) | -0.13 | -0.12 | -0.15 | -0.28 |
| Profit factor | 0.77 | 0.78 | 0.74 | 0.58 |
| Return % | -41.94 | -29.06 | -18.19 | -69.55 |
| CAGR % | -10.51 | -9.53 | -12.77 | -21.56 |
| Max drawdown % | -45.70 | -33.60 | -20.77 | -70.70 |
| Sharpe | -1.57 | -1.43 | -1.88 | -3.37 |
| Sortino | -1.51 | -1.37 | -1.83 | -3.07 |
| Exposure % | 53.02 | 52.77 | 53.59 | 53.15 |
| Avg bars held | 26.45 | 27.18 | 24.90 | 26.45 |
| Longest losing streak | 11 | 11 | 6 | 11 |

Out-of-sample starts **2025-06-05 08:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 277 | ✅ |
| min_profit_factor | 1.30 | 0.74 | ❌ |
| max_drawdown_pct | 25 | 20.80 | ✅ |
| min_expectancy_r | 0.15 | -0.15 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.28 | ❌ |

## Exits

stop: 370, time_stop: 255, target: 234, end_of_data: 1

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
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 24) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 24) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 1.5}, 'time_stop_bars': 48}
```

Trades: `data/results/20261123-141227-ict-sweep-cisd-poi-tuned-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

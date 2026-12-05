---
type: backtest
strategy: "[[ICT Sweep CISD POI v3 tight stop]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v3 tight stop BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v3.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043345-ict-sweep-cisd-poi-v3-tight-stop-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 1133 | 793 | 340 | 1148 |
| Win rate % | 28.51 | 27.62 | 30.59 | 26.31 |
| Avg win (R) | 1.99 | 2.02 | 1.93 | 1.74 |
| Avg loss (R) | -1.38 | -1.34 | -1.48 | -1.82 |
| Expectancy (R) | -0.42 | -0.41 | -0.44 | -0.88 |
| Profit factor | 0.64 | 0.63 | 0.69 | 0.42 |
| Return % | -78.20 | -68.43 | -30.94 | -96.54 |
| CAGR % | -26.61 | -28.43 | -22.17 | -49.49 |
| Max drawdown % | -78.94 | -69.85 | -31.51 | -96.58 |
| Sharpe | -2.65 | -2.83 | -2.22 | -5.62 |
| Sortino | -2.35 | -2.51 | -1.97 | -4.51 |
| Exposure % | 44.26 | 44.11 | 44.61 | 43.76 |
| Avg bars held | 16.85 | 16.80 | 16.98 | 16.44 |
| Longest losing streak | 16 | 16 | 15 | 17 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 340 | ✅ |
| min_profit_factor | 1.30 | 0.69 | ❌ |
| max_drawdown_pct | 25 | 31.50 | ❌ |
| min_expectancy_r | 0.15 | -0.44 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.88 | ❌ |

## Exits

stop: 734, target: 221, time_stop: 177, end_of_data: 1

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
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 4) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 4) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 48}
```

Trades: `data/results/20261203-043345-ict-sweep-cisd-poi-v3-tight-stop-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

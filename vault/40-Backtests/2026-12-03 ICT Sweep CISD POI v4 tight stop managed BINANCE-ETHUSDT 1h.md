---
type: backtest
strategy: "[[ICT Sweep CISD POI v4 tight stop managed]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v4 tight stop managed BINANCE-ETHUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v4.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043346-ict-sweep-cisd-poi-v4-tight-stop-managed-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 1227 | 853 | 374 | 1255 |
| Win rate % | 44.58 | 44.43 | 44.92 | 38.88 |
| Avg win (R) | 0.77 | 0.76 | 0.78 | 0.64 |
| Avg loss (R) | -1.29 | -1.31 | -1.26 | -1.55 |
| Expectancy (R) | -0.37 | -0.39 | -0.34 | -0.70 |
| Profit factor | 0.55 | 0.55 | 0.57 | 0.35 |
| Return % | -81.80 | -70.14 | -39.05 | -96.14 |
| CAGR % | -29.25 | -29.58 | -28.48 | -48.38 |
| Max drawdown % | -82.19 | -70.88 | -39.50 | -96.19 |
| Sharpe | -4.10 | -4.21 | -3.88 | -7.28 |
| Sortino | -3.12 | -3.20 | -2.95 | -4.94 |
| Exposure % | 36.81 | 36.81 | 36.82 | 35.92 |
| Avg bars held | 12.94 | 13.03 | 12.74 | 12.35 |
| Longest losing streak | 14 | 14 | 10 | 15 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 374 | ✅ |
| min_profit_factor | 1.30 | 0.57 | ❌ |
| max_drawdown_pct | 25 | 39.50 | ❌ |
| min_expectancy_r | 0.15 | -0.34 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.70 | ❌ |

## Exits

stop: 950, target: 140, time_stop: 96, stop_gap: 41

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
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 4) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 4) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261203-043346-ict-sweep-cisd-poi-v4-tight-stop-managed-BINANCE-ETHUSDT-1h-trades.csv`

## What we learned

- 

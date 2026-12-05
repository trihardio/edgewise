---
type: backtest
strategy: "[[ICT Sweep CISD POI v2 managed]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v2 managed BINANCE-ETHUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043347-ict-sweep-cisd-poi-v2-managed-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 965 | 665 | 300 | 975 |
| Win rate % | 45.91 | 45.11 | 47.67 | 42.56 |
| Avg win (R) | 0.78 | 0.80 | 0.75 | 0.67 |
| Avg loss (R) | -1.12 | -1.13 | -1.11 | -1.32 |
| Expectancy (R) | -0.25 | -0.26 | -0.23 | -0.47 |
| Profit factor | 0.63 | 0.63 | 0.66 | 0.43 |
| Return % | -63.18 | -50.75 | -25.24 | -85.39 |
| CAGR % | -18.37 | -18.58 | -17.87 | -32.34 |
| Max drawdown % | -64.21 | -52.10 | -27.68 | -85.66 |
| Sharpe | -2.80 | -2.86 | -2.67 | -5.15 |
| Sortino | -2.37 | -2.41 | -2.29 | -3.99 |
| Exposure % | 44.69 | 44.35 | 45.49 | 44.40 |
| Avg bars held | 19.98 | 20.14 | 19.62 | 19.64 |
| Longest losing streak | 15 | 15 | 12 | 15 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 300 | ✅ |
| min_profit_factor | 1.30 | 0.66 | ❌ |
| max_drawdown_pct | 25 | 27.70 | ❌ |
| min_expectancy_r | 0.15 | -0.23 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.47 | ❌ |

## Exits

stop: 671, time_stop: 161, target: 118, stop_gap: 15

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
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261203-043347-ict-sweep-cisd-poi-v2-managed-BINANCE-ETHUSDT-1h-trades.csv`

## What we learned

- 

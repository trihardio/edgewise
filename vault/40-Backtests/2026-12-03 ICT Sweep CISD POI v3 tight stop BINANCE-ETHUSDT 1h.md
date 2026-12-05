---
type: backtest
strategy: "[[ICT Sweep CISD POI v3 tight stop]]"
symbols: [BINANCE:ETHUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v3 tight stop BINANCE-ETHUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v3.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043344-ict-sweep-cisd-poi-v3-tight-stop-BINANCE-ETHUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 1061 | 732 | 329 | 1063 |
| Win rate % | 28.75 | 27.60 | 31.31 | 26.90 |
| Avg win (R) | 1.97 | 1.98 | 1.96 | 1.82 |
| Avg loss (R) | -1.28 | -1.29 | -1.27 | -1.59 |
| Expectancy (R) | -0.35 | -0.39 | -0.26 | -0.67 |
| Profit factor | 0.67 | 0.65 | 0.76 | 0.49 |
| Return % | -75.20 | -65.61 | -27.87 | -93.07 |
| CAGR % | -24.66 | -26.64 | -19.84 | -41.85 |
| Max drawdown % | -75.44 | -65.95 | -33.67 | -93.13 |
| Sharpe | -2.50 | -2.76 | -1.90 | -4.62 |
| Sortino | -2.20 | -2.41 | -1.71 | -3.75 |
| Exposure % | 42.39 | 42.31 | 42.58 | 42.40 |
| Avg bars held | 17.23 | 17.45 | 16.75 | 17.21 |
| Longest losing streak | 22 | 22 | 11 | 22 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 329 | ✅ |
| min_profit_factor | 1.30 | 0.76 | ❌ |
| max_drawdown_pct | 25 | 33.70 | ❌ |
| min_expectancy_r | 0.15 | -0.26 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.67 | ❌ |

## Exits

stop: 708, target: 190, time_stop: 163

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

Trades: `data/results/20261203-043344-ict-sweep-cisd-poi-v3-tight-stop-BINANCE-ETHUSDT-1h-trades.csv`

## What we learned

- 

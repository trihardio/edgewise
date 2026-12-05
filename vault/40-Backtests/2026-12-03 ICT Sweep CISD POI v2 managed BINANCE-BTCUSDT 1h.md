---
type: backtest
strategy: "[[ICT Sweep CISD POI v2 managed]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-12-03
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-12-03
---
# 2026-12-03 ICT Sweep CISD POI v2 managed BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261203-043347-ict-sweep-cisd-poi-v2-managed-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 1048 | 729 | 319 | 1073 |
| Win rate % | 47.52 | 47.19 | 48.28 | 42.12 |
| Avg win (R) | 0.75 | 0.76 | 0.74 | 0.61 |
| Avg loss (R) | -1.15 | -1.13 | -1.19 | -1.32 |
| Expectancy (R) | -0.24 | -0.24 | -0.26 | -0.51 |
| Profit factor | 0.63 | 0.63 | 0.63 | 0.38 |
| Return % | -65.68 | -53.20 | -26.68 | -89.97 |
| CAGR % | -19.53 | -19.77 | -18.95 | -37.32 |
| Max drawdown % | -66.10 | -53.58 | -28.03 | -90.10 |
| Sharpe | -2.90 | -2.93 | -2.84 | -5.88 |
| Sortino | -2.48 | -2.52 | -2.41 | -4.55 |
| Exposure % | 46.41 | 45.93 | 47.54 | 45.76 |
| Avg bars held | 19.10 | 19.02 | 19.29 | 18.40 |
| Longest losing streak | 8 | 8 | 6 | 12 |

Out-of-sample starts **2025-06-12 01:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 319 | ✅ |
| min_profit_factor | 1.30 | 0.63 | ❌ |
| max_drawdown_pct | 25 | 28.00 | ❌ |
| min_expectancy_r | 0.15 | -0.26 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.51 | ❌ |

## Exits

stop: 693, time_stop: 183, target: 141, stop_gap: 30, end_of_data: 1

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

Trades: `data/results/20261203-043347-ict-sweep-cisd-poi-v2-managed-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

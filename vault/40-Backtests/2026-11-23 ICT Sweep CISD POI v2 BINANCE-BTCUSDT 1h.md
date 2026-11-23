---
type: backtest
strategy: "[[ICT Sweep CISD POI v2]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2021-01-01 → 2026-11-23
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Sweep CISD POI v2 BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-172229-ict-sweep-cisd-poi-v2-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 432 | 306 | 126 | 432 |
| Win rate % | 43.06 | 41.83 | 46.03 | 39.35 |
| Avg win (R) | 0.81 | 0.73 | 0.99 | 0.80 |
| Avg loss (R) | -0.74 | -0.76 | -0.71 | -0.78 |
| Expectancy (R) | -0.07 | -0.13 | 0.07 | -0.16 |
| Profit factor | 0.81 | 0.69 | 1.19 | 0.65 |
| Return % | -14.91 | -18.71 | 4.68 | -29.16 |
| CAGR % | -2.70 | -4.90 | 2.62 | -5.68 |
| Max drawdown % | -19.78 | -19.78 | -3.54 | -30.61 |
| Sharpe | -0.69 | -1.31 | 0.67 | -1.49 |
| Sortino | -0.47 | -0.91 | 0.44 | -0.99 |
| Exposure % | 28.24 | 28.93 | 26.61 | 28.20 |
| Avg bars held | 33.76 | 34.18 | 32.73 | 33.72 |
| Longest losing streak | 8 | 8 | 7 | 8 |

Out-of-sample starts **2025-02-16 02:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 126 | ✅ |
| min_profit_factor | 1.30 | 1.19 | ❌ |
| max_drawdown_pct | 25 | 3.50 | ✅ |
| min_expectancy_r | 0.15 | 0.07 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.16 | ❌ |

## Exits

time_stop: 215, stop: 131, target: 86

## Rules tested

```yaml
long:
  - swept_l > 0
  - cisd_l > 0
  - poi_bull(3)
  - close > ema200
  - trend_up
  - (close - lowest(low, 48)) > 0.01 * 1.0 * close
  confluences (min 1.0): In discount, Retraced 50%+ of the leg, London or NY AM kill zone
short:
  - swept_h > 0
  - cisd_h > 0
  - poi_bear(3)
  - close < ema200
  - trend_dn
  - (highest(high, 48) - close) > 0.01 * 1.0 * close
  confluences (min 1.0): In premium, Retraced 50%+ of the leg, London or NY AM kill zone
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 48) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 48) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 1.5}, 'time_stop_bars': 48}
```

Trades: `data/results/20261123-172229-ict-sweep-cisd-poi-v2-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

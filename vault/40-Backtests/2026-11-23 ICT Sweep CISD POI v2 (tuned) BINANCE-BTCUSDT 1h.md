---
type: backtest
strategy: "[[ICT Sweep CISD POI v2 (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-11-23
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Sweep CISD POI v2 (tuned) BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/ict-sweep-cisd-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-142202-ict-sweep-cisd-poi-v2-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 357 | 251 | 106 | 357 |
| Win rate % | 45.38 | 45.82 | 44.34 | 40.34 |
| Avg win (R) | 0.66 | 0.63 | 0.74 | 0.68 |
| Avg loss (R) | -0.58 | -0.60 | -0.55 | -0.60 |
| Expectancy (R) | -0.02 | -0.04 | 0.02 | -0.08 |
| Profit factor | 0.94 | 0.88 | 1.07 | 0.76 |
| Return % | -3.58 | -4.62 | 1.09 | -13.91 |
| CAGR % | -0.74 | -1.37 | 0.74 | -3.01 |
| Max drawdown % | -6.10 | -6.10 | -4.89 | -14.99 |
| Sharpe | -0.21 | -0.40 | 0.25 | -0.91 |
| Sortino | -0.16 | -0.31 | 0.19 | -0.69 |
| Exposure % | 33.42 | 33.68 | 32.82 | 33.36 |
| Avg bars held | 40.17 | 40.30 | 39.85 | 40.08 |
| Longest losing streak | 6 | 6 | 6 | 8 |

Out-of-sample starts **2025-06-05 08:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 106 | ✅ |
| min_profit_factor | 1.30 | 1.07 | ❌ |
| max_drawdown_pct | 25 | 4.90 | ✅ |
| min_expectancy_r | 0.15 | 0.02 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.08 | ❌ |

## Exits

time_stop: 241, stop: 69, target: 47

## Rules tested

```yaml
long:
  - swept_l > 0
  - cisd_l > 0
  - poi_bull(3)
  - close > ema200
  - trend_up
  - (close - lowest(low, 72)) > 0.01 * 1.5 * close
  confluences (min 1.0): In discount, Retraced 50%+ of the leg, London or NY AM kill zone
short:
  - swept_h > 0
  - cisd_h > 0
  - poi_bear(3)
  - close < ema200
  - trend_dn
  - (highest(high, 72) - close) > 0.01 * 1.5 * close
  confluences (min 1.0): In premium, Retraced 50%+ of the leg, London or NY AM kill zone
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 72) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 72) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 1.5}, 'time_stop_bars': 48}
```

Trades: `data/results/20261123-142202-ict-sweep-cisd-poi-v2-tuned-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

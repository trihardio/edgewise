---
type: backtest
strategy: "[[ICT Sweep + FVG (example)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2023-01-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Sweep + FVG (example) BINANCE-BTCUSDT 1h

**Verdict: ITERATE** · spec `strategies/examples/ict-sweep-fvg.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-140833-ict-sweep-fvg-example-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 164 | 122 | 42 | 164 |
| Win rate % | 34.15 | 35.25 | 30.95 | 31.10 |
| Avg win (R) | 1.49 | 1.53 | 1.37 | 1.44 |
| Avg loss (R) | -1.11 | -1.06 | -1.23 | -1.30 |
| Expectancy (R) | -0.22 | -0.15 | -0.43 | -0.45 |
| Profit factor | 0.75 | 0.80 | 0.62 | 0.57 |
| Return % | -12.68 | -8.11 | -4.98 | -24.47 |
| CAGR % | -3.42 | -3.05 | -4.27 | -6.95 |
| Max drawdown % | -16.67 | -10.82 | -8.86 | -25.85 |
| Sharpe | -0.84 | -0.71 | -1.23 | -1.70 |
| Sortino | -0.35 | -0.30 | -0.49 | -0.66 |
| Exposure % | 11.34 | 11.90 | 10.03 | 11.28 |
| Avg bars held | 23.60 | 23.30 | 24.45 | 23.48 |
| Longest losing streak | 11 | 7 | 11 | 11 |

Out-of-sample starts **2025-09-22 20:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 42 | ❌ |
| min_profit_factor | 1.30 | 0.62 | ❌ |
| max_drawdown_pct | 25 | 8.90 | ✅ |
| min_expectancy_r | 0.15 | -0.43 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.45 | ❌ |

## Exits

stop: 89, time_stop: 44, target: 31

## Rules tested

```yaml
long:
  - swept > 0
  - shifted > 0
  - in_fvg_bull(15)
  confluences (min 2.0): HTF bias up, In discount of 50-bar range, London or NY AM kill zone, Displacement candle recently
exit: {'stop': {'type': 'expr', 'value': 'close - swing_low(3) + 0.2 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48}
```

Trades: `data/results/20261123-140833-ict-sweep-fvg-example-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

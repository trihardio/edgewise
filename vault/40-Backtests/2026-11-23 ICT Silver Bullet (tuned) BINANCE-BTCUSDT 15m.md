---
type: backtest
strategy: "[[ICT Silver Bullet (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 15m
period: 2025-01-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Silver Bullet (tuned) BINANCE-BTCUSDT 15m

**Verdict: ITERATE** · spec `strategies/ict-silver-bullet.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-141437-ict-silver-bullet-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 213 | 155 | 58 | 213 |
| Win rate % | 30.99 | 34.84 | 20.69 | 23.94 |
| Avg win (R) | 0.70 | 0.68 | 0.83 | 0.59 |
| Avg loss (R) | -0.95 | -0.98 | -0.89 | -1.23 |
| Expectancy (R) | -0.44 | -0.40 | -0.54 | -0.79 |
| Profit factor | 0.36 | 0.39 | 0.28 | 0.18 |
| Return % | -32.26 | -23.44 | -11.52 | -49.95 |
| CAGR % | -18.58 | -18.24 | -19.38 | -30.60 |
| Max drawdown % | -32.69 | -23.97 | -12.32 | -50.18 |
| Sharpe | -4.32 | -4.05 | -5.13 | -6.99 |
| Sortino | -1.13 | -1.10 | -1.19 | -1.69 |
| Exposure % | 3.83 | 3.99 | 3.47 | 3.82 |
| Avg bars held | 11.94 | 11.95 | 11.91 | 11.90 |
| Longest losing streak | 14 | 14 | 14 | 14 |

Out-of-sample starts **2026-04-30 02:45:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 58 | ❌ |
| min_profit_factor | 1.30 | 0.28 | ❌ |
| max_drawdown_pct | 25 | 12.30 | ✅ |
| min_expectancy_r | 0.15 | -0.54 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.79 | ❌ |

## Exits

time_stop: 110, stop: 73, target: 30

## Rules tested

```yaml
long:
  - window
  - highest(sweep_low(3), 16) > 0
  - in_fvg_bull(8)
  confluences (min 2.0): Structure shifted up (BOS), In the day's discount, CISD up
short:
  - window
  - highest(sweep_high(3), 16) > 0
  - in_fvg_bear(8)
  confluences (min 2.0): Structure shifted down (BOS), In the day's premium, CISD down
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 16) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 16) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 1.5}, 'time_stop_bars': 16}
```

Trades: `data/results/20261123-141437-ict-silver-bullet-tuned-BINANCE-BTCUSDT-15m-trades.csv`

## What we learned

- 

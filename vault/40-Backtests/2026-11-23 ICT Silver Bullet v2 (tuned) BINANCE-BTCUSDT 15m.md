---
type: backtest
strategy: "[[ICT Silver Bullet v2 (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 15m
period: 2025-01-01 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 ICT Silver Bullet v2 (tuned) BINANCE-BTCUSDT 15m

**Verdict: ITERATE** · spec `strategies/ict-silver-bullet-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-142340-ict-silver-bullet-v2-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 112 | 81 | 31 | 112 |
| Win rate % | 44.64 | 40.74 | 54.84 | 36.61 |
| Avg win (R) | 0.89 | 0.95 | 0.77 | 0.74 |
| Avg loss (R) | -0.94 | -0.97 | -0.83 | -1.08 |
| Expectancy (R) | -0.12 | -0.19 | 0.05 | -0.41 |
| Profit factor | 0.74 | 0.66 | 1.12 | 0.40 |
| Return % | -7.01 | -7.59 | 0.63 | -19.87 |
| CAGR % | -3.76 | -5.78 | 1.12 | -11.03 |
| Max drawdown % | -8.94 | -8.94 | -1.64 | -20.37 |
| Sharpe | -0.95 | -1.44 | 0.32 | -2.78 |
| Sortino | -0.20 | -0.29 | 0.08 | -0.53 |
| Exposure % | 2.00 | 1.98 | 2.03 | 2.02 |
| Avg bars held | 11.85 | 11.38 | 13.06 | 11.96 |
| Longest losing streak | 6 | 6 | 3 | 6 |

Out-of-sample starts **2026-04-30 02:45:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 31 | ❌ |
| min_profit_factor | 1.30 | 1.12 | ❌ |
| max_drawdown_pct | 25 | 1.60 | ✅ |
| min_expectancy_r | 0.15 | 0.05 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.41 | ❌ |

## Exits

time_stop: 60, stop: 33, target: 19

## Rules tested

```yaml
long:
  - window
  - highest(sweep_low(3), 8) > 0
  - in_fvg_bull(8)
  - close > htf
  - weekday('America/New_York') < 5
  confluences (min 0.0): Structure shifted up (BOS), In the day's discount, CISD up
short:
  - window
  - highest(sweep_high(3), 8) > 0
  - in_fvg_bear(8)
  - close < htf
  - weekday('America/New_York') < 5
  confluences (min 0.0): Structure shifted down (BOS), In the day's premium, CISD down
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 16) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 16) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2}, 'time_stop_bars': 16}
```

Trades: `data/results/20261123-142340-ict-silver-bullet-v2-tuned-BINANCE-BTCUSDT-15m-trades.csv`

## What we learned

- 

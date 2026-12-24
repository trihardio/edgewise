---
type: backtest
strategy: "[[ICT Sweep CISD POI v4 tight stop managed (tuned)]]"
symbols: [BYBIT:TAOUSDT.P]
timeframe: 1d
period: 2024-01-30 → 2026-12-23
engine: native
verdict: iterate
tags: [backtest]
source: lemma
updated: 2026-12-23
---
# 2026-12-23 ICT Sweep CISD POI v4 tight stop managed (tuned) BYBIT-TAOUSDT.P 1d

**Verdict: ITERATE** · spec `strategies/ict-sweep-cisd-poi-v4.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261223-231733-ict-sweep-cisd-poi-v4-tight-stop-managed-tuned-BYBIT-TAOUSDT.P.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 69 | 55 | 14 | 70 |
| Win rate % | 47.83 | 45.45 | 57.14 | 47.14 |
| Avg win (R) | 0.93 | 1.02 | 0.63 | 0.93 |
| Avg loss (R) | -1.02 | -1.04 | -0.94 | -1.08 |
| Expectancy (R) | -0.09 | -0.10 | -0.05 | -0.13 |
| Profit factor | 0.83 | 0.82 | 0.88 | 0.77 |
| Return % | -3.19 | -2.87 | -0.33 | -4.58 |
| CAGR % | -1.11 | -1.42 | -0.38 | -1.60 |
| Max drawdown % | -6.22 | -6.22 | -2.26 | -6.80 |
| Sharpe | -0.44 | -0.52 | -0.21 | -0.63 |
| Sortino | -0.42 | -0.50 | -0.22 | -0.57 |
| VaR 95%, one bar % | 0.17 | 0.18 | 0.14 | 0.17 |
| Expected shortfall 97.5%, one bar % | 0.46 | 0.51 | 0.28 | 0.50 |
| Longest time under water (days) | 698.00 | 380.00 | 190.00 | 698.00 |
| Worst 5% of trades, mean (R) | -1.19 | -1.20 | -1.07 | -1.37 |
| Exposure % | 46.74 | 49.53 | 40.25 | 46.93 |
| Avg bars held | 7.17 | 6.67 | 9.14 | 7.10 |
| Longest losing streak | 10 | 10 | 3 | 10 |

Out-of-sample starts **2026-02-09 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 14 | ❌ |
| min_profit_factor | 1.30 | 0.88 | ❌ |
| max_drawdown_pct | 25 | 2.30 | ✅ |
| min_expectancy_r | 0.15 | -0.05 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.08 | ❌ |

## Exits

stop: 54, target: 12, time_stop: 2, end_of_data: 1

## Rules tested

```yaml
long:
  - swept_l > 0
  - cisd_l > 0
  - poi_bull(3)
  confluences (min 0.0): In discount, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias up
short:
  - swept_h > 0
  - cisd_h > 0
  - poi_bear(3)
  confluences (min 0.0): In premium, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 4) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 4) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261223-231733-ict-sweep-cisd-poi-v4-tight-stop-managed-tuned-BYBIT-TAOUSDT.P-1d-trades.csv`

## What we learned

- 

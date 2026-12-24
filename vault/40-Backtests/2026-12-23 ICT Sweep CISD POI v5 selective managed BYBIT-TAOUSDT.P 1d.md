---
type: backtest
strategy: "[[ICT Sweep CISD POI v5 selective managed]]"
symbols: [BYBIT:TAOUSDT.P]
timeframe: 1d
period: 2024-01-30 → 2026-12-23
engine: native
verdict: iterate
tags: [backtest]
source: lemma
updated: 2026-12-23
---
# 2026-12-23 ICT Sweep CISD POI v5 selective managed BYBIT-TAOUSDT.P 1d

**Verdict: ITERATE** · spec `strategies/ict-sweep-cisd-poi-v5.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261223-231605-ict-sweep-cisd-poi-v5-selective-managed-BYBIT-TAOUSDT.P.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 0 | 0 | 0 | 0 |
| Win rate % |  |  |  |  |
| Avg win (R) |  |  |  |  |
| Avg loss (R) |  |  |  |  |
| Expectancy (R) |  |  |  |  |
| Profit factor |  |  |  |  |
| Return % | 0.00 | 0.00 |  | 0.00 |
| CAGR % | 0.00 | 0.00 |  | 0.00 |
| Max drawdown % | 0.00 | 0.00 |  | 0.00 |
| Sharpe | 0.00 | 0.00 |  | 0.00 |
| Sortino | 0.00 | 0.00 |  | 0.00 |
| VaR 95%, one bar % | -0.00 | -0.00 |  | -0.00 |
| Expected shortfall 97.5%, one bar % | -0.00 | -0.00 |  | -0.00 |
| Longest time under water (days) | 0.00 | 0.00 |  | 0.00 |
| Worst 5% of trades, mean (R) |  |  |  |  |
| Exposure % |  |  |  |  |
| Avg bars held |  |  |  |  |
| Longest losing streak |  |  |  |  |

Out-of-sample starts **2026-02-09 00:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 0 | ❌ |
| min_profit_factor | 1.30 | 0 | ❌ |
| max_drawdown_pct | 25 | 0 | ✅ |
| min_expectancy_r | 0.15 | 0 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | 0 | ❌ |

## Exits

n/a

## Rules tested

```yaml
long:
  - swept_l > 0
  - cisd_l > 0
  - poi_bull(3)
  confluences (min 3.0): In discount, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias up
short:
  - swept_h > 0
  - cisd_h > 0
  - poi_bear(3)
  confluences (min 3.0): In premium, Retraced 50%+ of the leg, London or NY AM kill zone, HTF bias down
exit: {'stop': {'type': 'expr', 'value': 'close - lowest(low, 12) + 0.1 * atr(14)'}, 'stop_short': {'type': 'expr', 'value': 'highest(high, 12) - close + 0.1 * atr(14)'}, 'target': {'type': 'rr', 'value': 2.5}, 'time_stop_bars': 48, 'manage': {'partials': [{'at_r': 1, 'pct': 50}], 'breakeven_at_r': 1}}
```

Trades: `data/results/20261223-231605-ict-sweep-cisd-poi-v5-selective-managed-BYBIT-TAOUSDT.P-1d-trades.csv`

## What we learned

- 

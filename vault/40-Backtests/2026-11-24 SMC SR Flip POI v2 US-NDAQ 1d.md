---
type: backtest
strategy: "[[SMC SR Flip POI v2]]"
symbols: [US:NDAQ]
timeframe: 1d
period: 2024-01-02 → 2026-11-23
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 SMC SR Flip POI v2 US-NDAQ 1d

**Verdict: ITERATE** · spec `strategies/smc-sr-flip-poi-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261124-053209-smc-sr-flip-poi-v2-US-NDAQ.png]]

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
| Exposure % |  |  |  |  |
| Avg bars held |  |  |  |  |
| Longest losing streak |  |  |  |  |

Out-of-sample starts **2026-01-12 00:00:00+00:00** (last 30% of bars).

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
  - sr_flip_bull(10, 0.15, 2, 30)
  - close > ema200
  - adx(14) > 20
  - highest(cisd_bull(2), 3) > 0
  confluences (min 1.0): Inside a POI, RSI above 50
short:
  - sr_flip_bear(10, 0.15, 2, 30)
  - close < ema200
  - adx(14) > 20
  - highest(cisd_bear(2), 3) > 0
  confluences (min 1.0): Inside a POI, RSI below 50
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 3.0}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 120}
```

Trades: `data/results/20261124-053209-smc-sr-flip-poi-v2-US-NDAQ-1d-trades.csv`

## What we learned

- 

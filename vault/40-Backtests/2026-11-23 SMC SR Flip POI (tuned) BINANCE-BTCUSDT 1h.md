---
type: backtest
strategy: "[[SMC SR Flip POI (tuned)]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
period: 2022-01-01 → 2026-11-23
engine: native
verdict: reject
tags: [backtest]
source: edgewise
updated: 2026-11-23
---
# 2026-11-23 SMC SR Flip POI (tuned) BINANCE-BTCUSDT 1h

**Verdict: REJECT** · spec `strategies/smc-sr-flip-poi.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261123-141321-smc-sr-flip-poi-tuned-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 910 | 622 | 288 | 930 |
| Win rate % | 32.53 | 33.92 | 29.51 | 30.11 |
| Avg win (R) | 2.16 | 2.13 | 2.21 | 2.06 |
| Avg loss (R) | -1.14 | -1.13 | -1.16 | -1.31 |
| Expectancy (R) | -0.07 | -0.02 | -0.16 | -0.30 |
| Profit factor | 0.92 | 0.97 | 0.80 | 0.71 |
| Return % | -27.43 | -6.44 | -22.37 | -74.83 |
| CAGR % | -6.34 | -1.92 | -15.83 | -24.55 |
| Max drawdown % | -35.04 | -15.07 | -27.15 | -75.37 |
| Sharpe | -0.53 | -0.12 | -1.45 | -2.41 |
| Sortino | -0.59 | -0.13 | -1.65 | -2.55 |
| Exposure % | 59.52 | 59.10 | 60.50 | 59.49 |
| Avg bars held | 28.06 | 28.53 | 27.04 | 27.44 |
| Longest losing streak | 17 | 17 | 13 | 17 |

Out-of-sample starts **2025-06-05 08:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 288 | ✅ |
| min_profit_factor | 1.30 | 0.80 | ❌ |
| max_drawdown_pct | 25 | 27.20 | ❌ |
| min_expectancy_r | 0.15 | -0.17 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.30 | ❌ |

## Exits

stop: 578, target: 190, time_stop: 142

## Rules tested

```yaml
long:
  - sr_flip_bull(10, 0.15, 2, 15)
  confluences (min 1.0): Inside a POI, CISD up in the last 3 bars, HTF bias up, RSI above 50
short:
  - sr_flip_bear(10, 0.15, 2, 15)
  confluences (min 1.0): Inside a POI, CISD down in the last 3 bars, HTF bias down, RSI below 50
exit: {'stop': {'type': 'atr', 'length': 14, 'mult': 2.0}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 72}
```

Trades: `data/results/20261123-141321-smc-sr-flip-poi-tuned-BINANCE-BTCUSDT-1h-trades.csv`

## What we learned

- 

---
type: backtest
strategy: "[[Crypto EMA200 CISD Short v2]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2018-01-01 → 2026-11-28
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 Crypto EMA200 CISD Short v2 BINANCE-BTCUSDT 4h

**Verdict: ITERATE** · spec `strategies/crypto-ema200-cisd-short-v2.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261128-205432-crypto-ema200-cisd-short-v2-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 7 | 5 | 2 | 7 |
| Win rate % | 57.14 | 40.00 | 100.00 | 57.14 |
| Avg win (R) | 2.27 | 2.93 | 1.60 | 2.20 |
| Avg loss (R) | -1.10 | -1.10 | 0.00 | -1.21 |
| Expectancy (R) | 0.82 | 0.51 | 1.60 | 0.74 |
| Profit factor | 3.08 | 2.06 | ∞ | 2.72 |
| Return % | 5.13 | 2.62 | 2.44 | 4.64 |
| CAGR % | 0.56 | 0.42 | 0.91 | 0.51 |
| Max drawdown % | -2.28 | -2.28 | -1.14 | -2.46 |
| Sharpe | 0.60 | 0.46 | 0.90 | 0.54 |
| Sortino | 0.12 | 0.08 | 0.27 | 0.10 |
| Exposure % | 1.33 | 1.16 | 1.73 | 1.33 |
| Avg bars held | 37.14 | 31.80 | 50.50 | 37.14 |
| Longest losing streak | 2 | 2 | 0 | 2 |

Out-of-sample starts **2024-03-28 12:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2 | ❌ |
| min_profit_factor | 1.30 | ∞ | ✅ |
| max_drawdown_pct | 25 | 1.10 | ✅ |
| min_expectancy_r | 0.15 | 1.60 | ✅ |
| min_oos_to_is_ratio | 0.50 | 3.12 | ✅ |
| must_survive_2x_costs | True | 0.74 | ✅ |

## Exits

stop: 3, target: 3, time_stop: 1

## Rules tested

```yaml
short:
  - cisd_bear(2)
  - highest(lowest(close > open, 2), 8) > 0
  - close < ema200
  - highest(high >= ema200 - 0.25 * atr14, 8) > 0
  - highest(close - ema200 - 0.5 * atr14, 8) < 0
  - prev(highest(close - ema200, 12), 8) < 0
  - fib618 or fib75
  - not (funding(3) < 0)
  confluences (min 3.0): Fib 0.75 area reached (max 0.886), Fib 0.618 area only (weak), Bearish order block, Buy-side sweep, BTC below its 400-bar average, Trigger volume (RVOL 20 above 1.2)
exit: {'stop': {'type': 'expr', 'value': 'max(highest(high, 8) + 0.5 * atr14 - close, 0.037 * close)'}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 84}
```

Trades: `data/results/20261128-205432-crypto-ema200-cisd-short-v2-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

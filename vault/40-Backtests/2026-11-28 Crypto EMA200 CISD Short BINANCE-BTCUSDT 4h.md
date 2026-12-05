---
type: backtest
strategy: "[[Crypto EMA200 CISD Short]]"
symbols: [BINANCE:BTCUSDT]
timeframe: 4h
period: 2018-01-01 → 2026-11-28
engine: native
verdict: iterate
tags: [backtest]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 Crypto EMA200 CISD Short BINANCE-BTCUSDT 4h

**Verdict: ITERATE** · spec `strategies/crypto-ema200-cisd-short.yaml` · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot fractional

![[assets/20261128-205255-crypto-ema200-cisd-short-BINANCE-BTCUSDT.png]]

## Results

| Metric | All | In-sample | Out-of-sample | 2× costs |
|---|---|---|---|---|
| Trades | 4 | 2 | 2 | 4 |
| Win rate % | 100.00 | 100.00 | 100.00 | 100.00 |
| Avg win (R) | 2.27 | 2.93 | 1.60 | 2.20 |
| Avg loss (R) | 0.00 | 0.00 | 0.00 | 0.00 |
| Expectancy (R) | 2.27 | 2.93 | 1.60 | 2.20 |
| Profit factor | ∞ | ∞ | ∞ | ∞ |
| Return % | 7.75 | 5.18 | 2.44 | 7.49 |
| CAGR % | 0.84 | 0.81 | 0.91 | 0.81 |
| Max drawdown % | -1.14 | -0.65 | -1.14 | -1.14 |
| Sharpe | 1.04 | 1.15 | 0.90 | 1.01 |
| Sortino | 0.21 | 0.15 | 0.27 | 0.20 |
| Exposure % | 0.84 | 0.46 | 1.73 | 0.84 |
| Avg bars held | 41.00 | 31.50 | 50.50 | 41.00 |
| Longest losing streak | 0 | 0 | 0 | 0 |

Out-of-sample starts **2024-03-28 12:00:00+00:00** (last 30% of bars).

## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2 | ❌ |
| min_profit_factor | 1.30 | ∞ | ✅ |
| max_drawdown_pct | 25 | 1.10 | ✅ |
| min_expectancy_r | 0.15 | 1.60 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.54 | ✅ |
| must_survive_2x_costs | True | 2.19 | ✅ |

## Exits

target: 3, time_stop: 1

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
  confluences (min 4.0): Fib 0.75 area reached (max 0.886), Fib 0.618 area only (weak), Bearish order block, Buy-side sweep, BTC below its 400-bar average, Trigger volume (RVOL 20 above 1.2)
exit: {'stop': {'type': 'expr', 'value': 'max(highest(high, 8) + 0.5 * atr14 - close, 0.037 * close)'}, 'target': {'type': 'rr', 'value': 3}, 'time_stop_bars': 84}
```

Trades: `data/results/20261128-205255-crypto-ema200-cisd-short-BINANCE-BTCUSDT-4h-trades.csv`

## What we learned

- 

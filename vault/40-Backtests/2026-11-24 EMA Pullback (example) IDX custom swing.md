---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [IDX custom]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 EMA Pullback (example) IDX custom swing

**Pooled result: works on 0 of 2 stocks with trades (2 tested); pooled OOS expectancy -0.41R over 16 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/examples/ema-pullback.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe custom, 2 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 2 / 2 / 0 |
| Positive share of stocks with trades | 0.0% |
| Median OOS expectancy (R) | -0.546 |
| Pooled OOS trades | 16 |
| Pooled OOS expectancy (R) | -0.411 |
| Pooled OOS win rate | 18.8% |
| Pooled OOS profit factor (in R) | 0.47 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 16 | ❌ |
| min_profit_factor | 1.30 | 0.47 | ❌ |
| min_expectancy_r | 0.15 | -0.41 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:TLKM | 11 | 27.3 | 0.73 | -0.186 |
| IDX:BBRI | 5 | 0.0 | 0.00 | -0.906 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2180 | 5 | 0.0 | 0.00 | -0.906 | -0.167 | -4.41 | -4.4 | 1/6 | iterate | `batch.ed7d9a7720f7.ema-pullback-example__IDX-BBRI__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2179 | 11 | 27.3 | 0.73 | -0.186 | -0.347 | -2.13 | -3.1 | 1/6 | iterate | `batch.ed7d9a7720f7.ema-pullback-example__IDX-TLKM__1d` |

## Caveats

- **Survivorship bias.** LQ45 is today's member list (config/universe/lq45.csv). Stocks that fell out of the index, were suspended or delisted are not here, so past results are biased upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 2 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 

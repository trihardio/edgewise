---
type: backtest
strategy: "[[IDX Elliott Wave 3 Swing]]"
symbols: [IDX custom]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Elliott Wave 3 Swing IDX custom swing

**Pooled result: works on 2 of 5 stocks with trades (5 tested); pooled OOS expectancy +0.13R over 12 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/idx-elliott-wave3-swing.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe custom, 5 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 5 / 5 / 2 |
| Positive share of stocks with trades | 40.0% |
| Median OOS expectancy (R) | -0.095 |
| Pooled OOS trades | 12 |
| Pooled OOS expectancy (R) | 0.128 |
| Pooled OOS win rate | 50.0% |
| Pooled OOS profit factor (in R) | 1.20 |
| Average trade, % of the position (net) | 3.19 |
| Average winner, % of the position (net) | 17.54 |
| Trades reaching the 10% minimum | 41.7% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 5 / 12 / 0.128 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 3 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 12 | ❌ |
| min_profit_factor | 1.30 | 1.20 | ❌ |
| max_drawdown_pct | 25 | 5.30 | ✅ |
| min_expectancy_r | 0.15 | 0.13 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.59 | ✅ |
| must_survive_2x_costs | True | 0.11 | ✅ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ADRO | 5 | 60.0 | 1.44 | 0.308 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.033 | 0.339 | -1.02 | -1.0 | 1/6 | iterate | `batch.3a35e151a9d8.idx-elliott-wave-3-swing__IDX-BBRI__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2181 | 2 | 50.0 | 0.78 | -0.095 | 0.229 | -0.24 | -1.5 | 2/6 | iterate | `batch.3a35e151a9d8.idx-elliott-wave-3-swing__IDX-BBCA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2180 | 2 | 100.0 |  | 1.678 | 0.405 | 3.34 | -0.8 | 5/6 | iterate | `batch.3a35e151a9d8.idx-elliott-wave-3-swing__IDX-TLKM__1d` |
| IDX:ASII | Astra International Tbk. | 2180 | 2 | 0.0 | 0.00 | -1.070 | 0.055 | -2.04 | -2.1 | 1/6 | iterate | `batch.3a35e151a9d8.idx-elliott-wave-3-swing__IDX-ASII__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2180 | 5 | 60.0 | 1.44 | 0.308 | 0.001 | 1.48 | -3.5 | 5/6 | iterate | `batch.3a35e151a9d8.idx-elliott-wave-3-swing__IDX-ADRO__1d` |

## Caveats

- **Survivorship bias.** custom is today's list (your own list). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 5 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 

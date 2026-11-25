---
type: backtest
strategy: "[[IDX 52-Week High Hold]]"
symbols: [IDX custom]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX 52-Week High Hold IDX custom swing

**Pooled result: works on 1 of 2 stocks with trades (6 tested); pooled OOS expectancy -0.45R over 3 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/idx-52w-high-hold.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe custom, 6 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 6 / 2 / 1 |
| Positive share of stocks with trades | 50.0% |
| Median OOS expectancy (R) | -0.142 |
| Pooled OOS trades | 3 |
| Pooled OOS expectancy (R) | -0.448 |
| Pooled OOS win rate | 33.3% |
| Pooled OOS profit factor (in R) | 0.37 |
| Average trade, % of the position (net) | -4.42 |
| Average winner, % of the position (net) | 3.58 |
| Trades reaching the 10% minimum | 0.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 3 / 3 / -0.448 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 3 | ❌ |
| min_profit_factor | 1.30 | 0.37 | ❌ |
| max_drawdown_pct | 25 | 2.10 | ✅ |
| min_expectancy_r | 0.15 | -0.45 | ❌ |
| min_oos_to_is_ratio | 0.50 | -8.45 | ❌ |
| must_survive_2x_costs | True | -0.10 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:MORA |  | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9ad566e3e703.idx-52-week-high-hold__IDX-MORA__1d` |
| IDX:ALKA |  | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9ad566e3e703.idx-52-week-high-hold__IDX-ALKA__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2181 | 0 |  |  |  | 0.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.9ad566e3e703.idx-52-week-high-hold__IDX-BBRI__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2181 | 1 | 100.0 |  | 0.778 | -0.008 | 0.70 | -1.2 | 3/6 | iterate | `batch.9ad566e3e703.idx-52-week-high-hold__IDX-BBCA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2180 | 2 | 0.0 | 0.00 | -1.062 | 0.234 | -2.09 | -3.9 | 1/6 | iterate | `batch.9ad566e3e703.idx-52-week-high-hold__IDX-TLKM__1d` |
| IDX:AGAR |  | 1681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9ad566e3e703.idx-52-week-high-hold__IDX-AGAR__1d` |

## Caveats

- **Survivorship bias.** custom is today's list (your own list). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 6 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 

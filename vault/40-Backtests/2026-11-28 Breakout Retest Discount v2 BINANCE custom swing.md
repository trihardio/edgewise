---
type: backtest
strategy: "[[Breakout Retest Discount v2]]"
symbols: [BINANCE custom]
timeframe: 4h
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 Breakout Retest Discount v2 BINANCE custom swing

**Pooled result: works on 1 of 3 stocks with trades (3 tested); pooled OOS expectancy -0.11R over 134 trades: no edge**

Spec `strategies/breakout-retest-discount-v2.yaml` · swing mode (4h bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe custom, 3 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 10.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 3 / 3 / 1 |
| Positive share of stocks with trades | 33.3% |
| Median OOS expectancy (R) | -0.002 |
| Pooled OOS trades | 134 |
| Pooled OOS expectancy (R) | -0.107 |
| Pooled OOS win rate | 23.1% |
| Pooled OOS profit factor (in R) | 0.67 |
| Average trade, % of the position (net) | -0.68 |
| Average winner, % of the position (net) | 4.28 |
| Trades reaching the 10% minimum | 3.7% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 134 | ✅ |
| min_profit_factor | 1.30 | 0.67 | ❌ |
| max_drawdown_pct | 25 | 9.00 | ✅ |
| min_expectancy_r | 0.15 | -0.11 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.76 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **9,129** (-8.71%), max drawdown -11.9%, 134 trades taken, 0 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BYBIT:BTCUSDT.P | 47 | 27.7 | 1.24 | 0.068 |
| BYBIT:WIFUSDT.P | 29 | 27.6 | 0.99 | -0.002 |
| BINANCE:SOLUSDT.P | 58 | 17.2 | 0.25 | -0.303 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:SOLUSDT.P |  | 13597 | 58 | 17.2 | 0.25 | -0.303 | -1.076 | -6.40 | -6.6 | 1/6 | iterate | `batch.176c0c362b54.breakout-retest-discount-v2__BINANCE-SOLUSDT.P__4h` |
| BYBIT:WIFUSDT.P |  | 6311 | 29 | 27.6 | 0.99 | -0.002 | -0.116 | -0.05 | -3.3 | 1/6 | iterate | `batch.176c0c362b54.breakout-retest-discount-v2__BYBIT-WIFUSDT.P__4h` |
| BYBIT:BTCUSDT.P |  | 14634 | 47 | 27.7 | 1.24 | 0.068 | -0.006 | 1.54 | -2.2 | 1/6 | iterate | `batch.176c0c362b54.breakout-retest-discount-v2__BYBIT-BTCUSDT.P__4h` |

## Caveats

- **Survivorship bias.** custom is today's list (your own list). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 3 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 4h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.crypto` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 

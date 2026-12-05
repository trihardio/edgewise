---
type: backtest
strategy: "[[Crypto Crash Rebound]]"
symbols: [BINANCE Binance top 40]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 Crypto Crash Rebound BINANCE Binance top 40 swing

**Pooled result: works on 11 of 23 coins with trades (38 tested); pooled OOS expectancy +0.12R over 39 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/crypto-crash-rebound.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe Binance top 40, 40 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 38 / 23 / 11 |
| Positive share of stocks with trades | 47.8% |
| Median OOS expectancy (R) | -0.026 |
| Pooled OOS trades | 39 |
| Pooled OOS expectancy (R) | 0.124 |
| Pooled OOS win rate | 51.3% |
| Pooled OOS profit factor (in R) | 1.34 |
| Average trade, % of the position (net) | 0.99 |
| Average winner, % of the position (net) | 13.96 |
| Trades reaching the 10% minimum | 30.8% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 3 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 39 | ❌ |
| min_profit_factor | 1.30 | 1.34 | ✅ |
| max_drawdown_pct | 25 | 6.20 | ✅ |
| min_expectancy_r | 0.15 | 0.12 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.48 | ❌ |
| must_survive_2x_costs | True | 0.20 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **9,683** (-3.17%), max drawdown -7.0%, 27 trades taken, 12 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:AAVEUSDT | 3 | 66.7 | 2.12 | 0.396 |
| BINANCE:INJUSDT | 3 | 33.3 | 1.58 | 0.239 |
| BINANCE:ADAUSDT | 3 | 33.3 | 0.48 | -0.202 |
| BINANCE:DOGEUSDT | 3 | 66.7 | 0.32 | -0.233 |
| BINANCE:ZECUSDT | 3 | 33.3 | 0.34 | -0.448 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 3252 | 0 |  |  |  | -0.255 | 0.00 | 0.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-BTCUSDT__1d` |
| BINANCE:ETHUSDT | ETH | 3252 | 2 | 100.0 |  | 1.224 | -0.299 | 2.46 | -0.6 | 3/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-ETHUSDT__1d` |
| BINANCE:ZECUSDT | ZEC | 2808 | 3 | 33.3 | 0.34 | -0.448 | -0.240 | -1.35 | -2.1 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-ZECUSDT__1d` |
| BINANCE:SOLUSDT | SOL | 2299 | 2 | 50.0 | 2.59 | 0.854 | 0.256 | 1.68 | -1.8 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-SOLUSDT__1d` |
| BINANCE:XRPUSDT | XRP | 3129 | 1 | 100.0 |  | 0.167 | 0.205 | 0.17 | -0.3 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-XRPUSDT__1d` |
| BINANCE:BNBUSDT | BNB | 3252 | 0 |  |  |  | 0.216 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-BNBUSDT__1d` |
| BINANCE:NEARUSDT | NEAR | 2235 | 1 | 0.0 | 0.00 | -0.311 | 0.719 | -0.31 | -0.5 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-NEARUSDT__1d` |
| BINANCE:PORTALUSDT | PORTAL | 1002 | 0 |  |  |  | -0.511 | 0.00 | 0.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-PORTALUSDT__1d` |
| BINANCE:UNIUSDT | UNI | 2262 | 1 | 100.0 |  | 0.194 | 0.738 | 0.19 | -0.2 | 4/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-UNIUSDT__1d` |
| BINANCE:PEPEUSDT | PEPE | 1302 | 1 | 0.0 | 0.00 | -1.076 | 0.493 | -1.08 | -2.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-PEPEUSDT__1d` |
| BINANCE:TRXUSDT | TRX | 3091 | 0 |  |  |  | 0.174 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-TRXUSDT__1d` |
| BINANCE:DOGEUSDT | DOGE | 2702 | 3 | 66.7 | 0.32 | -0.233 | 0.503 | -0.70 | -1.3 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-DOGEUSDT__1d` |
| BINANCE:SUIUSDT | SUI | 1304 | 1 | 0.0 | 0.00 | -1.040 | 0.578 | -1.04 | -1.7 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-SUIUSDT__1d` |
| BINANCE:HAEDALUSDT | HAEDAL | 555 | 0 |  |  |  | -0.727 | 0.00 | 0.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-HAEDALUSDT__1d` |
| BINANCE:LINKUSDT | LINK | 2872 | 2 | 100.0 |  | 0.479 | 0.124 | 0.96 | -0.4 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-LINKUSDT__1d` |
| BINANCE:MMTUSDT | MMT | 388 | 1 | 0.0 | 0.00 | -1.067 |  | -1.07 | -1.9 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-MMTUSDT__1d` |
| BINANCE:ENAUSDT | ENA | 969 | 0 |  |  |  | -0.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-ENAUSDT__1d` |
| BINANCE:LTCUSDT | LTC | 3252 | 2 | 100.0 |  | 0.970 | 0.362 | 1.95 | -0.3 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-LTCUSDT__1d` |
| BINANCE:ADAUSDT | ADA | 3146 | 3 | 33.3 | 0.48 | -0.202 | 0.520 | -0.61 | -2.7 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-ADAUSDT__1d` |
| BINANCE:INITUSDT | INIT | 582 | 0 |  |  |  | 0.157 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-INITUSDT__1d` |
| BINANCE:FETUSDT | FET | 2829 | 1 | 0.0 | 0.00 | -0.411 | 0.105 | -0.41 | -0.5 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-FETUSDT__1d` |
| BINANCE:BLURUSDT | BLUR | 1099 | 1 | 0.0 | 0.00 | -1.060 | -0.060 | -1.06 | -2.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-BLURUSDT__1d` |
| BINANCE:TAOUSDT | TAO | 960 | 1 | 100.0 |  | 3.344 | 0.922 | 3.34 | -0.7 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-TAOUSDT__1d` |
| BINANCE:WLDUSDT | WLD | 1222 | 0 |  |  |  | 0.214 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-WLDUSDT__1d` |
| BINANCE:AAVEUSDT | AAVE | 2234 | 3 | 66.7 | 2.12 | 0.396 | 0.489 | 1.17 | -2.3 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-AAVEUSDT__1d` |
| BINANCE:PUMPUSDT | PUMP | 442 | 0 |  |  |  | 0.174 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-PUMPUSDT__1d` |
| BINANCE:INJUSDT | INJ | 2228 | 3 | 33.3 | 1.58 | 0.239 | 0.344 | 0.70 | -1.1 | 5/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-INJUSDT__1d` |
| BINANCE:BCHUSDT | BCH | 2556 | 0 |  |  |  | 0.420 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-BCHUSDT__1d` |
| BINANCE:ZROUSDT | ZRO | 890 | 0 |  |  |  | -0.169 | 0.00 | 0.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-ZROUSDT__1d` |
| BINANCE:AVAXUSDT | AVAX | 2257 | 2 | 0.0 | 0.00 | -0.631 | 0.679 | -1.26 | -1.5 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-AVAXUSDT__1d` |
| BINANCE:CFGUSDT | CFG | 256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-CFGUSDT__1d` |
| BINANCE:SEIUSDT | SEI | 1200 | 0 |  |  |  | 1.004 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-SEIUSDT__1d` |
| BINANCE:SSVUSDT | SSV | 1372 | 2 | 50.0 | 0.57 | -0.026 | 0.419 | 0.01 | -2.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-SSVUSDT__1d` |
| BINANCE:WLFIUSDT | WLFI | 452 | 0 |  |  |  | 0.607 | 0.00 | 0.0 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-WLFIUSDT__1d` |
| BINANCE:LISTAUSDT | LISTA | 890 | 1 | 100.0 |  | 1.037 |  | 1.04 | -0.6 | 4/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-LISTAUSDT__1d` |
| BINANCE:XLMUSDT | XLM | 3102 | 1 | 0.0 | 0.00 | -0.136 | 0.250 | -0.14 | -0.3 | 2/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-XLMUSDT__1d` |
| BINANCE:HEIUSDT | HEI | 652 | 0 |  |  |  | -0.339 | 0.00 | 0.0 | 1/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-HEIUSDT__1d` |
| BINANCE:HBARUSDT | HBAR | 2616 | 1 | 100.0 |  | 0.184 | 0.843 | 0.18 | -0.3 | 4/6 | iterate | `batch.ee982b2b4834.crypto-crash-rebound__BINANCE-HBARUSDT__1d` |

## Not tested

- BINANCE:HYPEUSDT: only 64 1d bars since 2018-01-01 (need at least 200)
- BINANCE:GRAMUSDT: only 148 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** Binance top 40 is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 40 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 1d bars, 24/7 in UTC; the rule windows count bars.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.crypto` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
